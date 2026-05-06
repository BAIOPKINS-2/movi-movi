
from flask import Blueprint, request, jsonify
import hashlib
import hmac
import secrets

from utils.db import get_db

auth_bp = Blueprint("auth", __name__)

DEV_LOGIN_ALIAS = "lin"
DEV_LOGIN_PASSWORD = "psw"
DEV_LOGIN_USER_ID = 1

ITALIAN_TO_CANONICAL = {
    "basso": "low",
    "medio": "medium",
    "alto": "high",
    "allenamento": "fitness",
    "rilassamento": "relax",
    "recupero": "recovery",
    "casa": "home",
}


def normalize_value(value, default=None):
    if value is None:
        return default
    return ITALIAN_TO_CANONICAL.get(str(value).strip().lower(), value)


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200000)
    return f"pbkdf2_sha256${salt}${digest.hex()}"


def verify_password(password, stored_value):
    if not stored_value or not stored_value.startswith("pbkdf2_sha256$"):
        return False
    _, salt, expected_hash = stored_value.split("$", 2)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200000)
    return hmac.compare_digest(digest.hex(), expected_hash)


def ensure_gym_auth_columns():
    conn = get_db()
    try:
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(gyms)").fetchall()}
        if "email" not in cols:
            conn.execute("ALTER TABLE gyms ADD COLUMN email TEXT")
        if "password" not in cols:
            conn.execute("ALTER TABLE gyms ADD COLUMN password TEXT")
        if "created_at" not in cols:
            conn.execute("ALTER TABLE gyms ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP")
        conn.commit()
    finally:
        conn.close()


def create_user_account(data):
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    name = (data.get("name") or "").strip() or email.split("@")[0].replace(".", " ").title()
    energy_level = normalize_value(data.get("energy_level", "medium"), "medium")
    stress_level = normalize_value(data.get("stress_level", "medium"), "medium")
    goal = normalize_value(data.get("goal", "movement"), "movement")
    location_type = normalize_value(data.get("preferred_location") or data.get("location_type", "home"), "home")
    available_time = int(data.get("available_time", 30) or 30)

    if not email or not password:
        return {"ok": False, "message": "Email e password sono obbligatorie."}, 400

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, hash_password(password)))
        user_id = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO user_profiles (
                user_id, name, energy_level, stress_level, goal, location_type, available_time
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, name, energy_level, stress_level, goal, location_type, available_time),
        )
        conn.commit()
        return {"ok": True, "message": "Account creato con successo.", "user_id": user_id}, 201
    except Exception as exc:
        conn.rollback()
        error = "Esiste già un account con questa email." if "UNIQUE" in str(exc).upper() else str(exc)
        return {"ok": False, "message": error}, 400
    finally:
        conn.close()


def authenticate_user_account(email, password):
    email = (email or "").strip().lower()
    password = (password or "").strip()
    if email == DEV_LOGIN_ALIAS and password.lower() == DEV_LOGIN_PASSWORD:
        return {"ok": True, "message": "Modalità sviluppo attivata.", "user_id": DEV_LOGIN_USER_ID, "type": "user"}, 200
    conn = get_db()
    try:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    finally:
        conn.close()

    if user and verify_password(password, user["password"]):
        return {"ok": True, "message": "Login effettuato.", "user_id": user["id"], "type": "user"}, 200
    return {"ok": False, "message": "Credenziali non valide."}, 401


def create_gym_account(data):
    ensure_gym_auth_columns()
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    address = data.get("address")
    city = data.get("city")

    if not name or not email or not password:
        return {"ok": False, "message": "Nome centro, email e password sono obbligatori."}, 400

    conn = get_db()
    try:
        conn.execute(
            """
            INSERT INTO gyms (name, email, password, address, city, latitude, longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (name, email, hash_password(password), address, city, latitude, longitude),
        )
        conn.commit()
        gym_id = conn.execute("SELECT id FROM gyms WHERE email = ?", (email,)).fetchone()["id"]
        return {"ok": True, "message": "Centro creato con successo.", "gym_id": gym_id}, 201
    except Exception as exc:
        conn.rollback()
        error = "Esiste già un centro con questa email." if "UNIQUE" in str(exc).upper() else str(exc)
        return {"ok": False, "message": error}, 400
    finally:
        conn.close()


def authenticate_gym_account(email, password):
    ensure_gym_auth_columns()
    email = (email or "").strip().lower()
    conn = get_db()
    try:
        gym = conn.execute("SELECT * FROM gyms WHERE email = ?", (email,)).fetchone()
    finally:
        conn.close()

    if gym and gym["password"] and verify_password(password or "", gym["password"]):
        return {"ok": True, "message": "Login centro effettuato.", "gym_id": gym["id"], "type": "gym"}, 200
    return {"ok": False, "message": "Credenziali centro non valide."}, 401


@auth_bp.route("/register", methods=["POST"])
def register_user():
    result, status = create_user_account(request.get_json() or {})
    if result["ok"]:
        return jsonify({"message": result["message"], "user_id": result["user_id"]}), status
    return jsonify({"error": result["message"]}), status


@auth_bp.route("/login", methods=["POST"])
def login_user():
    data = request.get_json() or {}
    result, status = authenticate_user_account(data.get("email"), data.get("password"))
    if result["ok"]:
        return jsonify({"message": result["message"], "user_id": result["user_id"], "type": "user"}), status
    return jsonify({"error": result["message"]}), status


@auth_bp.route("/gym/register", methods=["POST"])
def register_gym():
    result, status = create_gym_account(request.get_json() or {})
    if result["ok"]:
        return jsonify({"message": result["message"], "gym_id": result["gym_id"]}), status
    return jsonify({"error": result["message"]}), status


@auth_bp.route("/gym/login", methods=["POST"])
def login_gym():
    data = request.get_json() or {}
    result, status = authenticate_gym_account(data.get("email"), data.get("password"))
    if result["ok"]:
        return jsonify({"message": result["message"], "gym_id": result["gym_id"], "type": "gym"}), status
    return jsonify({"error": result["message"]}), status
