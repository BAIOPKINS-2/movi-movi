from utils.db import get_db


def create_activity(
    gym_id,
    name,
    description,
    goal,
    duration,
    intensity,
    location_type="gym",
    equipment_required="none",
    min_energy="low",
    max_stress="high",
    is_social=False,
):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO activities (
                name, description, goal, intensity, duration,
                location_type, equipment_required, min_energy, max_stress, is_social
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                description,
                goal,
                intensity,
                duration,
                location_type,
                equipment_required,
                min_energy,
                max_stress,
                int(bool(is_social)),
            ),
        )
        activity_id = cursor.lastrowid

        if gym_id is not None:
            cursor.execute(
                """
                INSERT OR IGNORE INTO gym_activities (gym_id, activity_id)
                VALUES (?, ?)
                """,
                (gym_id, activity_id),
            )

        conn.commit()
        return activity_id
    finally:
        conn.close()


def get_gym_activities(gym_id):
    conn = get_db()
    try:
        rows = conn.execute(
            """
            SELECT a.*
            FROM activities a
            INNER JOIN gym_activities ga ON ga.activity_id = a.id
            WHERE ga.gym_id = ?
            ORDER BY a.created_at DESC, a.id DESC
            """,
            (gym_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_activity(activity_id):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM activities WHERE id = ?",
            (activity_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_all_activities():
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM activities ORDER BY created_at DESC, id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def update_activity(
    activity_id,
    name,
    description,
    goal,
    duration,
    intensity,
    location_type="gym",
    equipment_required="none",
    min_energy="low",
    max_stress="high",
    is_social=False,
):
    conn = get_db()
    try:
        conn.execute(
            """
            UPDATE activities
            SET
                name = ?,
                description = ?,
                goal = ?,
                intensity = ?,
                duration = ?,
                location_type = ?,
                equipment_required = ?,
                min_energy = ?,
                max_stress = ?,
                is_social = ?
            WHERE id = ?
            """,
            (
                name,
                description,
                goal,
                intensity,
                duration,
                location_type,
                equipment_required,
                min_energy,
                max_stress,
                int(bool(is_social)),
                activity_id,
            ),
        )
        conn.commit()
        return True
    finally:
        conn.close()


def delete_activity(activity_id):
    conn = get_db()
    try:
        conn.execute("DELETE FROM gym_activities WHERE activity_id = ?", (activity_id,))
        conn.execute("DELETE FROM activities WHERE id = ?", (activity_id,))
        conn.commit()
        return True
    finally:
        conn.close()
