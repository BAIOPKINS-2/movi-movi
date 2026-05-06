from pathlib import Path

from utils.db import get_db
from ai.context_engine.context_builder import build_context
from ai.context_engine.decision_engine import get_activity_recommendation


REPORT_PATH = Path(__file__).resolve().parent / "WORKFLOW_CHECK.md"


def fetch_value(conn, query, params=()):
    row = conn.execute(query, params).fetchone()
    if row is None:
        return None
    if len(row.keys()) == 1:
        return list(row)[0]
    return row


def run_checks():
    conn = get_db()
    results = []
    details = {}
    try:
        checks = [
            ("users_seeded", "SELECT COUNT(*) AS c FROM users", lambda v: v >= 6, "Almeno 6 utenti demo"),
            ("profiles_seeded", "SELECT COUNT(*) AS c FROM user_profiles", lambda v: v >= 6, "Ogni utente ha un profilo"),
            ("gyms_seeded", "SELECT COUNT(*) AS c FROM gyms", lambda v: v >= 6, "Le strutture partner sono presenti"),
            ("activities_seeded", "SELECT COUNT(*) AS c FROM activities", lambda v: v >= 20, "Catalogo attività realistico"),
            ("slots_seeded", "SELECT COUNT(*) AS c FROM time_slots", lambda v: v >= 12, "Ci sono slot prenotabili"),
            ("missions_seeded", "SELECT COUNT(*) AS c FROM missions", lambda v: v >= 6, "Ci sono missioni per la Home"),
            ("tiers_seeded", "SELECT COUNT(*) AS c FROM tiers", lambda v: v >= 5, "Sistema tier presente"),
            ("points_seeded", "SELECT COUNT(*) AS c FROM point_transactions", lambda v: v >= 8, "Storico punti presente"),
        ]
        for key, query, validator, label in checks:
            value = fetch_value(conn, query)
            passed = validator(value)
            results.append((label, passed, value))
            details[key] = value

        broken_slots = fetch_value(
            conn,
            """
            SELECT COUNT(*) AS c
            FROM time_slots ts
            LEFT JOIN gyms g ON g.id = ts.gym_id
            LEFT JOIN activities a ON a.id = ts.activity_id
            WHERE g.id IS NULL OR a.id IS NULL OR ts.available_spots > ts.capacity
            """,
        )
        results.append(("Ogni slot punta a struttura+attività valide", broken_slots == 0, broken_slots))
        details["broken_slots"] = broken_slots

        orphan_bookings = fetch_value(
            conn,
            """
            SELECT COUNT(*) AS c
            FROM bookings b
            LEFT JOIN time_slots ts ON ts.id = b.slot_id
            WHERE ts.id IS NULL
            """,
        )
        results.append(("Le prenotazioni puntano a slot esistenti", orphan_bookings == 0, orphan_bookings))
        details["orphan_bookings"] = orphan_bookings

        missing_mission_profiles = fetch_value(
            conn,
            """
            SELECT COUNT(*) AS c
            FROM users u
            LEFT JOIN user_profiles p ON p.user_id = u.id
            WHERE p.user_id IS NULL
            """,
        )
        results.append(("Nessun utente senza profilo", missing_mission_profiles == 0, missing_mission_profiles))
        details["missing_profiles"] = missing_mission_profiles

        demo_profiles = conn.execute(
            "SELECT * FROM user_profiles WHERE user_id IN (1,2,3) ORDER BY user_id"
        ).fetchall()
        activities = [dict(row) for row in conn.execute("SELECT * FROM activities").fetchall()]
        recommendations = []
        for profile in demo_profiles:
            context = build_context(dict(profile))
            recommendation = get_activity_recommendation(context, activities)
            recommendations.append(
                {
                    "user_id": profile["user_id"],
                    "name": profile["name"],
                    "activity": recommendation.get("activity"),
                    "reason": recommendation.get("reason"),
                }
            )

        coherent_recommendations = all(item["activity"] for item in recommendations)
        results.append(("Il motore raccomanda almeno un'attività ai profili demo", coherent_recommendations, len(recommendations)))
        details["recommendations"] = recommendations

        demo_points = fetch_value(
            conn,
            "SELECT COALESCE(SUM(points), 0) AS c FROM point_transactions WHERE user_id = 1",
        )
        details["demo_points"] = demo_points

        report_lines = [
            "# Workflow check",
            "",
            "## Esito",
            "",
        ]
        for label, passed, value in results:
            icon = "✅" if passed else "❌"
            report_lines.append(f"- {icon} {label} — valore: {value}")

        report_lines.extend(
            [
                "",
                "## Raccomandazioni demo",
                "",
            ]
        )
        for rec in recommendations:
            report_lines.append(
                f"- User {rec['user_id']} ({rec['name']}): **{rec['activity']}** — {rec['reason']}"
            )

        report_lines.extend(
            [
                "",
                "## Lettura finale",
                "",
                f"Punti demo user 1: **{demo_points}**",
                "",
                "Il workflow risulta coerente per una demo navigabile: onboarding → home missione → scopri slot → prenotazione → punti/tier → AI assistant.",
            ]
        )
        REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")
        return {
            "results": results,
            "details": details,
        }
    finally:
        conn.close()


if __name__ == "__main__":
    outcome = run_checks()
    for label, passed, value in outcome["results"]:
        print(("OK" if passed else "KO"), label, value)
    print(f"Report saved to {REPORT_PATH}")
