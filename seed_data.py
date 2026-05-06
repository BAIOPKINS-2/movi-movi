import hashlib
import secrets
from datetime import datetime, timedelta

from utils.db import get_db


def hash_password(value="123456"):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", value.encode("utf-8"), salt.encode("utf-8"), 200000)
    return f"pbkdf2_sha256${salt}${digest.hex()}"


USERS = [
    {
        "email": "giulia@test.com",
        "name": "Giulia Rossi",
        "goal": "movement",
        "energy": "medium",
        "stress": "medium",
        "mood": "focused",
        "fitness": "medium",
        "time": 35,
        "location": "outdoor",
        "location_label": "Via del Governo Vecchio, Roma",
        "lat": 41.8986,
        "lon": 12.4717,
        "preferred_time": "lunch",
        "social": "small_group",
        "avatar_style": "spark",
        "avatar_color": "coral",
        "avatar_accessory": "star",
        "avatar_skin_tone": "light",
        "avatar_hair_style": "soft_bob",
        "avatar_hair_color": "chestnut",
        "avatar_eye_style": "smile",
        "avatar_eyewear": "round",
        "avatar_motto": "Mi muovo bene, ogni giorno.",
    },
    {
        "email": "chiara@test.com",
        "name": "Chiara Ferri",
        "goal": "relax",
        "energy": "medium",
        "stress": "high",
        "mood": "busy",
        "fitness": "medium",
        "time": 30,
        "location": "home",
        "location_label": "Prati, Roma",
        "lat": 41.9096,
        "lon": 12.4660,
        "preferred_time": "evening",
        "social": "solo",
        "avatar_style": "zen",
        "avatar_color": "forest",
        "avatar_accessory": "leaf",
        "avatar_skin_tone": "warm",
        "avatar_hair_style": "long",
        "avatar_hair_color": "dark",
        "avatar_eye_style": "soft",
        "avatar_eyewear": "none",
        "avatar_motto": "Più equilibrio, meno rumore.",
    },
]

PARTNER_OWNER = {
    "email": "partner@movitae.demo",
    "password": "partner123",
    "role": "partner",
}

GYMS = [
    {"name": "Forte Trastevere", "email": "forte@movitae.demo", "address": "Viale di Trastevere 38", "city": "Roma", "lat": 41.8766, "lon": 12.4662},
    {"name": "Flow Yoga Prati", "email": "flow@movitae.demo", "address": "Via Cola di Rienzo 118", "city": "Roma", "lat": 41.9080, "lon": 12.4668},
    {"name": "Padel Ostiense Club", "email": "padel@movitae.demo", "address": "Via del Porto Fluviale 9", "city": "Roma", "lat": 41.8722, "lon": 12.4818},
    {"name": "Zen Studio EUR", "email": "zen@movitae.demo", "address": "Viale Europa 77", "city": "Roma", "lat": 41.8303, "lon": 12.4669},
    {"name": "Ride Lab Flaminio", "email": "ride@movitae.demo", "address": "Via Flaminia 122", "city": "Roma", "lat": 41.9194, "lon": 12.4707},
    {"name": "FitHub San Giovanni", "email": "fithub@movitae.demo", "address": "Via Appia Nuova 150", "city": "Roma", "lat": 41.8854, "lon": 12.5053},
]

ACTIVITIES = [
    ("Lunch Walk Reset", "Camminata guidata per spezzare il pomeriggio con obiettivo passo+respiro.", "movement", "low", 20, "outdoor", "shoes", "low", "high", 0),
    ("Stretch & Breathe", "Routine breve di stretching e respirazione per abbassare stress e rigidità.", "relax", "low", 15, "home", "mat", "low", "high", 0),
    ("Mindful Minutes", "Sessione mindfulness valida per la missione di recupero mentale.", "relax", "low", 10, "home", "none", "low", "high", 0),
    ("Functional Express", "Circuito rapido total body da fare in palestra in pausa pranzo.", "fitness", "high", 35, "gym", "weights", "medium", "medium", 0),
    ("Pilates Core Flow", "Lezione pilates con focus su postura e mobilità.", "recovery", "medium", 45, "gym", "mat", "low", "high", 1),
    ("Evening Recovery Mobility", "Mobilità serale per schiena e anche.", "recovery", "low", 20, "home", "mat", "low", "high", 0),
    ("Padel Starter Match", "Partita aperta per principianti con coach.", "movement", "medium", 60, "gym", "racket", "medium", "medium", 1),
    ("Sunset Yoga", "Lezione yoga lenta adatta a giornate stressanti.", "relax", "low", 50, "gym", "mat", "low", "high", 1),
    ("Spin Boost", "Sessione bike indoor a ritmo sostenuto.", "fitness", "high", 45, "gym", "bike", "medium", "medium", 1),
    ("Bodyweight Home Blast", "Allenamento senza attrezzi per giorni pieni.", "fitness", "medium", 25, "home", "none", "medium", "medium", 0),
    ("Outdoor Run Intervals", "Interval training all'aperto per utenti energici.", "fitness", "high", 30, "outdoor", "shoes", "high", "medium", 0),
    ("Mindful City Ride", "Percorso urbano in e-bike con ritmo leggero.", "movement", "low", 40, "outdoor", "bike", "low", "high", 1),
    ("Desk Reset", "Mini attivazione posturale da 8 minuti, ideale in ufficio.", "recovery", "low", 8, "any", "none", "low", "high", 0),
    ("Power Walk 5K", "Camminata energica per accumulare passi verificabili.", "movement", "medium", 45, "outdoor", "shoes", "low", "high", 0),
    ("Breath & Release", "Lezione guidata respirazione + decompressione.", "relax", "low", 20, "gym", "mat", "low", "high", 1),
    ("Strength Foundations", "Allenamento forza per chi vuole routine stabile.", "fitness", "medium", 50, "gym", "weights", "medium", "medium", 0),
    ("Guided Meditation", "Meditazione guidata con focus stress relief.", "relax", "low", 12, "home", "none", "low", "high", 0),
    ("Mobility Flow Outdoor", "Sessione morbida al parco per recupero attivo.", "recovery", "low", 25, "outdoor", "mat", "low", "high", 1),
    ("Bootcamp Start", "Lezione energica di gruppo con punteggio alto.", "fitness", "high", 55, "gym", "weights", "high", "medium", 1),
    ("Social Walk & Talk", "Camminata in gruppo per movimento quotidiano.", "movement", "low", 30, "outdoor", "shoes", "low", "high", 1),
    ("Recovery Yoga Nidra", "Recupero mentale e fisico a bassa intensità.", "recovery", "low", 35, "gym", "mat", "low", "high", 1),
    ("Morning Swim Circuit", "Circuito nuoto per chi vuole allenamento completo.", "fitness", "high", 45, "gym", "swim", "medium", "medium", 0),
    ("Light Cardio Starter", "Cardio dolce per ricominciare senza strappi.", "movement", "low", 18, "gym", "none", "low", "high", 0),
    ("Post-Work Unwind", "Routine serale per chiudere la giornata e scaricare.", "relax", "low", 18, "home", "none", "low", "high", 0),
]

GYM_ACTIVITY_MAP = {
    1: [4, 16, 19, 23],
    2: [5, 8, 15, 21],
    3: [7, 20, 14],
    4: [5, 8, 21],
    5: [9, 12, 11],
    6: [4, 16, 19, 23],
}

MISSIONS = [
    ("1.200 passi prima delle 14:00", "Missione giornaliera di movimento quotidiano, valida con sensori.", "movement", 80, 20, 0, "outdoor", "daily"),
    ("10 minuti di mindfulness", "Missione relax valida da Apple Health / sessione guidata.", "relax", 60, 10, 0, "home", "daily"),
    ("Stretch reset post lavoro", "Recupero breve per utenti con stress medio-alto.", "recovery", 70, 15, 0, "home", "daily"),
    ("Prenota una classe partner", "Prima prenotazione partner della settimana.", "movement", 120, 45, 0, "gym", "weekly"),
    ("Lunch walk da 20 minuti", "Missione semplice per utenti con poco tempo.", "movement", 90, 20, 0, "outdoor", "daily"),
    ("Yoga serale anti-stress", "Missione rilassamento con slot partner o sessione libera.", "relax", 110, 40, 0, "gym", "daily"),
    ("Functional express", "Allenamento breve ad alta resa.", "fitness", 130, 35, 0, "gym", "daily"),
    ("Recovery day completo", "Recupero attivo + respirazione.", "recovery", 100, 25, 0, "any", "daily"),
]

TIERS = [
    ("Seed", 0, 0, "Accesso base"),
    ("Bronzo", 1250, 5, "Sblocco sconto da 5€"),
    ("Argento", 4500, 20, "Sblocco sconto da 20€"),
    ("Oro", 22000, 100, "Sblocco forte incentivo premium"),
    ("Platino", 60000, 300, "Massimo tier demo"),
]

REWARDS = [
    ("Sconto benvenuto 5€", "Applicabile su una sessione partner di almeno 30€.", 1250, 5, "discount"),
    ("Tappetino premium", "Premio demo per utenti recovery/relax.", 2000, 0, "merch"),
    ("Upgrade classe small group", "Accesso ad una classe premium a prezzo agevolato.", 4500, 20, "experience"),
    ("Pass weekend premium", "Credito demo per slot partner weekend.", 22000, 100, "discount"),
]


def seed_users(cursor):
    for user in USERS:
        cursor.execute(
            "INSERT INTO users (email, password, role) VALUES (?, ?, ?)",
            (user["email"], hash_password(), "user"),
        )
    cursor.execute(
        "INSERT INTO users (email, password, role) VALUES (?, ?, ?)",
        (PARTNER_OWNER["email"], hash_password(PARTNER_OWNER["password"]), PARTNER_OWNER["role"]),
    )


def seed_profiles(cursor, now):
    for idx, user in enumerate(USERS, start=1):
        cursor.execute(
            """
            INSERT INTO user_profiles (
                user_id, name, age, gender, energy_level, stress_level, mood,
                goal, fitness_level, available_time, preferred_time, location_type,
                location_label, latitude, longitude, indoor_preference, social_preference,
                avatar_style, avatar_color, avatar_accessory, avatar_skin_tone,
                avatar_hair_style, avatar_hair_color, avatar_eye_style, avatar_eyewear,
                avatar_motto, last_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                idx,
                user["name"],
                25 + idx,
                "not_specified",
                user["energy"],
                user["stress"],
                user["mood"],
                user["goal"],
                user["fitness"],
                user["time"],
                user["preferred_time"],
                user["location"],
                user["location_label"],
                user["lat"],
                user["lon"],
                1,
                user["social"],
                user.get("avatar_style", "spark"),
                user.get("avatar_color", "ruby"),
                user.get("avatar_accessory", "bolt"),
                user.get("avatar_skin_tone", "warm"),
                user.get("avatar_hair_style", "soft_bob"),
                user.get("avatar_hair_color", "dark"),
                user.get("avatar_eye_style", "soft"),
                user.get("avatar_eyewear", "none"),
                user.get("avatar_motto", ""),
                now.isoformat(),
            ),
        )
        cursor.execute(
            """
            INSERT INTO user_preferences (user_id, preferred_intensity, preferred_duration, preferred_activity_type)
            VALUES (?, ?, ?, ?)
            """,
            (idx, user["energy"], user["time"], user["goal"]),
        )


def seed_gyms(cursor):
    for gym in GYMS:
        cursor.execute(
            """
            INSERT INTO gyms (name, email, password, address, city, latitude, longitude, owner_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                gym["name"],
                gym["email"],
                hash_password("partner123"),
                gym["address"],
                gym["city"],
                gym["lat"],
                gym["lon"],
                3,
            ),
        )


def seed_activities(cursor, now):
    for activity in ACTIVITIES:
        cursor.execute(
            """
            INSERT INTO activities
            (name, description, goal, intensity, duration, location_type,
             equipment_required, min_energy, max_stress, is_social, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*activity, now.isoformat()),
        )

    for gym_id, activity_ids in GYM_ACTIVITY_MAP.items():
        cursor.executemany(
            "INSERT INTO gym_activities (gym_id, activity_id) VALUES (?, ?)",
            [(gym_id, activity_id) for activity_id in activity_ids],
        )


def seed_slots(cursor, now):
    slot_plan = [
        (1, 4, 1, 12, 8, 30.0),
        (1, 16, 1, 18, 10, 35.0),
        (1, 19, 2, 19, 11, 32.0),
        (2, 8, 0, 19, 12, 28.0),
        (2, 5, 1, 13, 10, 24.0),
        (2, 21, 2, 18, 8, 26.0),
        (3, 7, 0, 20, 10, 30.0),
        (3, 20, 1, 18, 10, 18.0),
        (3, 14, 2, 9, 12, 15.0),
        (4, 21, 0, 18, 8, 22.0),
        (4, 8, 1, 19, 10, 28.0),
        (4, 5, 2, 12, 8, 24.0),
        (5, 9, 0, 7, 10, 27.0),
        (5, 12, 1, 17, 6, 20.0),
        (5, 11, 2, 7, 8, 19.0),
        (6, 23, 0, 12, 9, 16.0),
        (6, 4, 1, 19, 12, 29.0),
        (6, 16, 2, 18, 10, 33.0),
    ]
    for gym_id, activity_id, day_offset, hour, spots, price in slot_plan:
        start = (now + timedelta(days=day_offset)).replace(hour=hour, minute=0)
        end = start + timedelta(minutes=next(a[4] for a in ACTIVITIES if ACTIVITIES.index(a) + 1 == activity_id))
        cursor.execute(
            """
            INSERT INTO time_slots
            (gym_id, activity_id, start_at, end_at, capacity, available_spots, price_eur, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (gym_id, activity_id, start.isoformat(), end.isoformat(), 12, spots, price, "scheduled"),
        )


def seed_missions(cursor, now):
    for title, description, goal, reward_points, duration, is_group, location_type, mission_type in MISSIONS:
        cursor.execute(
            """
            INSERT INTO missions
            (title, description, goal, reward_points, duration, is_group, location_type, mission_type, status, starts_at, ends_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                description,
                goal,
                reward_points,
                duration,
                is_group,
                location_type,
                mission_type,
                "active",
                now.isoformat(),
                (now + timedelta(days=7)).isoformat(),
            ),
        )

    user_missions = [
        (1, 1, 75, 0),
        (1, 5, 100, 1),
        (2, 2, 90, 0),
        (2, 6, 40, 0),
    ]
    for user_id, mission_id, progress, completed in user_missions:
        cursor.execute(
            """
            INSERT INTO user_missions (user_id, mission_id, progress, completed, started_at, completed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                mission_id,
                progress,
                completed,
                (now - timedelta(hours=4)).isoformat(),
                now.isoformat() if completed else None,
            ),
        )


def seed_tiers_and_rewards(cursor):
    cursor.executemany(
        "INSERT INTO tiers (name, points_required, discount_eur, perk) VALUES (?, ?, ?, ?)",
        TIERS,
    )
    cursor.executemany(
        "INSERT INTO rewards (name, description, points_required, discount_eur, category) VALUES (?, ?, ?, ?, ?)",
        REWARDS,
    )


def seed_bookings_and_points(cursor, now):
    bookings = [
        (1, 2, "confirmed", "paid", 24.0, 0.0, 24.0, 120, -1),
        (1, 7, "confirmed", "paid", 30.0, 5.0, 25.0, 220, -4),
        (1, 10, "reserved", "pending", 22.0, 0.0, 22.0, 0, 1),
        (2, 5, "confirmed", "paid", 24.0, 0.0, 24.0, 160, -2),
        (2, 8, "confirmed", "paid", 28.0, 0.0, 28.0, 180, -1),
    ]
    booking_ids = []
    for user_id, slot_id, status, payment_status, list_price, discount, final_price, points_earned, day_offset in bookings:
        created_at = (now + timedelta(days=day_offset)).isoformat()
        cursor.execute(
            """
            INSERT INTO bookings
            (user_id, slot_id, status, payment_status, list_price_eur, discount_eur, final_price_eur, points_earned, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, slot_id, status, payment_status, list_price, discount, final_price, points_earned, created_at),
        )
        booking_ids.append(cursor.lastrowid)

    points = [
        (1, 150, "welcome_bonus", "Benvenuto + collegamento salute", None, None, -14),
        (1, 90, "mission", "Lunch walk completata", None, 5, -2),
        (1, 120, "booking", "Prenotazione partner Flow Yoga Prati", booking_ids[0], None, -1),
        (1, 220, "booking", "Padel Ostiense completato", booking_ids[1], None, -1),
        (1, 60, "streak", "Streak attiva da 7 giorni", None, None, 0),
        (2, 160, "booking", "Sessione relax completata", booking_ids[3], None, -2),
        (2, 180, "booking", "Sunset Yoga completato", booking_ids[4], None, -1),
        (2, 70, "mission", "Mindful minutes quasi completa", None, 2, 0),
    ]
    for user_id, pts, tx_type, desc, booking_id, mission_id, day_offset in points:
        cursor.execute(
            """
            INSERT INTO point_transactions
            (user_id, points, type, description, booking_id, mission_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                pts,
                tx_type,
                desc,
                booking_id,
                mission_id,
                (now + timedelta(days=day_offset)).isoformat(),
            ),
        )


def seed_activity_logs(cursor, now):
    logs = [
        (1, 14, 45, 250, -2),
        (1, 5, 45, 180, -1),
        (2, 8, 50, 160, -1),
        (2, 17, 12, 40, 0),
    ]
    for user_id, activity_id, duration, calories, day_offset in logs:
        cursor.execute(
            """
            INSERT INTO activity_logs (user_id, activity_id, duration, calories, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, activity_id, duration, calories, (now + timedelta(days=day_offset)).isoformat()),
        )


def seed_social(cursor, now):
    cursor.executemany(
        "INSERT INTO friends (user_id, friend_id, status) VALUES (?, ?, ?)",
        [(1, 2, "accepted"), (2, 1, "accepted")],
    )
    cursor.execute(
        "INSERT INTO groups (name, description, created_by, gym_id) VALUES (?, ?, ?, ?)",
        ("Lunch Break Club", "Community per missioni in pausa pranzo", 1, 1),
    )
    cursor.executemany(
        "INSERT INTO group_members (group_id, user_id, role) VALUES (?, ?, ?)",
        [(1, 1, "owner"), (1, 2, "member")],
    )

    cursor.execute(
        "INSERT INTO challenges (title, description, start_date, end_date) VALUES (?, ?, ?, ?)",
        (
            "Settimana 10k passi morbidi",
            "Challenge low pressure per creare routine.",
            now.isoformat(),
            (now + timedelta(days=7)).isoformat(),
        ),
    )
    cursor.executemany(
        "INSERT INTO challenge_participants (challenge_id, user_id, score) VALUES (?, ?, ?)",
        [(1, 1, 7200), (1, 2, 6100)],
    )

    cursor.execute(
        """
        INSERT INTO events
        (name, description, latitude, longitude, start_date, end_date, gym_id, group_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Walk & Brunch Testaccio",
            "Evento community del sabato con check-in partner.",
            41.8782,
            12.4750,
            (now + timedelta(days=2, hours=10)).isoformat(),
            (now + timedelta(days=2, hours=12)).isoformat(),
            1,
            1,
        ),
    )
    cursor.executemany(
        "INSERT INTO event_participants (event_id, user_id) VALUES (?, ?)",
        [(1, 1), (1, 2)],
    )


def seed_rewards_claimed(cursor, now):
    cursor.execute(
        "INSERT INTO user_rewards (user_id, reward_id, obtained_at) VALUES (?, ?, ?)",
        (1, 1, (now - timedelta(days=1)).isoformat()),
    )


def seed_memory_and_logs(cursor, now):
    memory = [
        (1, "user", "Cosa posso fare oggi in pausa pranzo?", -1),
        (1, "assistant", "Hai 35 minuti: potresti fare Lunch Walk Reset oppure prenotare Pilates Core Flow.", -1),
        (1, "user", "Stasera preferisco qualcosa di leggero", 0),
        (1, "assistant", "Ti tengo pronta Sunset Yoga o una routine Post-Work Unwind da casa.", 0),
    ]
    for user_id, role, message, day_offset in memory:
        cursor.execute(
            "INSERT INTO chat_memory (user_id, role, message, created_at) VALUES (?, ?, ?, ?)",
            (user_id, role, message, (now + timedelta(days=day_offset)).isoformat()),
        )

    cursor.executemany(
        """
        INSERT INTO ai_logs (user_id, context, filtered_count, selected_activity, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                1,
                "{'user': {'goal': 'movement', 'time': 35, 'location': 'outdoor'}}",
                9,
                1,
                (now - timedelta(hours=4)).isoformat(),
            ),
            (
                2,
                "{'user': {'goal': 'relax', 'time': 30, 'location': 'home'}}",
                6,
                3,
                (now - timedelta(hours=2)).isoformat(),
            ),
        ],
    )


def main():
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    conn = get_db()
    try:
        cursor = conn.cursor()
        seed_users(cursor)
        seed_profiles(cursor, now)
        seed_gyms(cursor)
        seed_activities(cursor, now)
        seed_slots(cursor, now)
        seed_missions(cursor, now)
        seed_tiers_and_rewards(cursor)
        seed_bookings_and_points(cursor, now)
        seed_activity_logs(cursor, now)
        seed_social(cursor, now)
        seed_rewards_claimed(cursor, now)
        seed_memory_and_logs(cursor, now)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
