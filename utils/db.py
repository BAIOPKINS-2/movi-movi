import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = os.getenv("MOVITAE_DB_PATH", str(BASE_DIR / "movitae.db"))


def _ensure_runtime_schema(conn):
    """Lightweight runtime migrations for demo environments."""
    booking_columns = {row[1] for row in conn.execute("PRAGMA table_info(bookings)").fetchall()}
    booking_wanted_columns = {
        "payment_method": "TEXT",
        "payment_reference": "TEXT",
        "payment_confirmed_at": "DATETIME",
        "otp_code": "TEXT",
        "otp_expires_at": "DATETIME",
        "access_code_status": "TEXT NOT NULL DEFAULT 'active'",
    }
    for column_name, column_type in booking_wanted_columns.items():
        if column_name not in booking_columns:
            conn.execute(f"ALTER TABLE bookings ADD COLUMN {column_name} {column_type}")

    profile_columns = {row[1] for row in conn.execute("PRAGMA table_info(user_profiles)").fetchall()}
    profile_wanted_columns = {
        "location_label": "TEXT",
        "preferred_activities": "TEXT",
        "onboarding_step": "TEXT NOT NULL DEFAULT 'welcome_1'",
        "onboarding_completed": "INTEGER NOT NULL DEFAULT 0",
        "permissions_map": "INTEGER NOT NULL DEFAULT 0",
        "permissions_notifications": "INTEGER NOT NULL DEFAULT 0",
        "commitment_signed": "INTEGER NOT NULL DEFAULT 0",
        "avatar_style": "TEXT NOT NULL DEFAULT 'spark'",
        "avatar_color": "TEXT NOT NULL DEFAULT 'ruby'",
        "avatar_accessory": "TEXT NOT NULL DEFAULT 'bolt'",
        "avatar_skin_tone": "TEXT NOT NULL DEFAULT 'warm'",
        "avatar_hair_style": "TEXT NOT NULL DEFAULT 'soft_bob'",
        "avatar_hair_color": "TEXT NOT NULL DEFAULT 'dark'",
        "avatar_eye_style": "TEXT NOT NULL DEFAULT 'soft'",
        "avatar_eyewear": "TEXT NOT NULL DEFAULT 'none'",
        "avatar_background": "TEXT NOT NULL DEFAULT 'sunrise'",
        "avatar_motto": "TEXT",
    }
    for column_name, column_type in profile_wanted_columns.items():
        if column_name not in profile_columns:
            conn.execute(f"ALTER TABLE user_profiles ADD COLUMN {column_name} {column_type}")
    conn.commit()


def get_db():
    """Create and return a SQLite connection with row access by name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    _ensure_runtime_schema(conn)
    return conn
