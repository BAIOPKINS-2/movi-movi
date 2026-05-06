import os
from datetime import datetime

from flask import Flask, jsonify, redirect, render_template, request, url_for
from dotenv import load_dotenv

from ai.chat import chat_bp, process_chat_request
from ai.context_engine.decision_engine import get_activity_recommendation
from api.routes import api
from auth.login import auth_bp, authenticate_gym_account, authenticate_user_account, create_gym_account, create_user_account
from services.demo_repository import (
    complete_mission,
    create_booking,
    get_checkout_data,
    regenerate_booking_otp,
    verify_booking_otp,
    get_booking_detail,
    get_bookings_data,
    get_business_data,
    get_dashboard_data,
    get_discover_data,
    get_onboarding_steps,
    get_onboarding_data,
    save_onboarding_step,
    get_rewards_data,
    get_settings_data,
    get_user_bundle,
    get_demo_profiles,
    update_avatar_profile,
    get_avatar_data,
    update_user_settings,
    get_gym_detail,
)
from utils.db import get_db

load_dotenv()

ROADMAP = [
    {
        "title": "Database demo coerente",
        "status": "done",
        "summary": "Schema ricreabile, seed realistico e dati demo coerenti col prodotto.",
        "when": "Fatto ora",
    },
    {
        "title": "Workflow verificato",
        "status": "done",
        "summary": "Missioni, prenotazioni, punti, tier e AI sono collegati in un flusso unico.",
        "when": "Verificato",
    },
    {
        "title": "UI user-oriented",
        "status": "done",
        "summary": "Navigazione mobile-first per Home, Scopri, Coach, Prenotazioni e Premi.",
        "when": "Adesso",
    },
    {
        "title": "API reali & deploy",
        "status": "next",
        "summary": "Collegare servizi esterni veri, passare a Postgres e pubblicare il prototipo.",
        "when": "Step successivo",
    },
]

PRODUCT_SECTIONS = [
    {"label": "Home", "endpoint": "dashboard"},
    {"label": "Onboarding", "endpoint": "onboarding"},
    {"label": "Scopri", "endpoint": "discover"},
    {"label": "Coach", "endpoint": "assistant_view"},
    {"label": "Prenotazioni", "endpoint": "bookings_view"},
    {"label": "Premi", "endpoint": "rewards"},
    {"label": "Business", "endpoint": "business"},
    {"label": "Settings", "endpoint": "settings"},
    {"label": "API Setup", "endpoint": "setup"},
]

API_CATALOG = [
    {
        "name": "OpenAI API",
        "kind": "Necessaria ora",
        "purpose": "Genera suggerimenti Movi AI quando vuoi una risposta realmente conversazionale.",
        "env": "OPENAI_API_KEY, OPENAI_MODEL",
        "setup": "Crea una chiave API, imposta il modello e salva i valori nel file .env.",
        "price_note": "Costo a consumo per token.",
    },
    {
        "name": "OpenWeather / WeatherKit",
        "kind": "Necessaria ora per meteo reale",
        "purpose": "Arricchisce il ranking con pioggia, temperatura e fallback outdoor/indoor.",
        "env": "OPENWEATHER_API_KEY oppure WEATHERKIT_*",
        "setup": "Per il prototipo web basta OpenWeather; per l'app iOS finale puoi usare WeatherKit.",
        "price_note": "OpenWeather ha free tier; WeatherKit è incluso con quota mensile Apple.",
    },
    {
        "name": "Apple Developer services",
        "kind": "Necessaria per iOS production",
        "purpose": "Sign in with Apple, HealthKit, APNs, TestFlight e WeatherKit per la versione iPhone.",
        "env": "APPLE_TEAM_ID, APPLE_KEY_ID, APPLE_PRIVATE_KEY",
        "setup": "Serve iscrizione Apple Developer, App ID e capability abilitate.",
        "price_note": "Membership annuale Apple.",
    },
    {
        "name": "Stripe / Stripe Connect",
        "kind": "Necessaria per booking reali",
        "purpose": "Gestisce pagamento utente, payout partner e logica Gym Shield.",
        "env": "STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, STRIPE_CONNECT_CLIENT_ID",
        "setup": "Crea account Stripe, abilita Connect, salva le chiavi e configura webhook.",
        "price_note": "Commissioni su transazione + eventuale costo Connect.",
    },
    {
        "name": "Supabase",
        "kind": "Consigliata per deploy",
        "purpose": "Postgres gestito, auth opzionale, storage e funzioni serverless.",
        "env": "SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY",
        "setup": "Crea progetto, esegui lo schema su Postgres e sposta le credenziali nel deployment.",
        "price_note": "Piano free e piano Pro con quote incluse.",
    },
    {
        "name": "PostHog",
        "kind": "Opzionale ma utile",
        "purpose": "Analytics di funnel: onboarding, mission completion, booking conversion, retention.",
        "env": "POSTHOG_KEY, POSTHOG_HOST",
        "setup": "Crea progetto, copia chiave e invia eventi dai punti chiave dell'app.",
        "price_note": "Ha una free tier ampia per analytics.",
    },
]

INTERNAL_ENDPOINTS = [
    {"method": "GET", "path": "/", "use": "Dashboard utente"},
    {"method": "GET", "path": "/discover", "use": "Catalogo strutture e slot"},
    {"method": "GET", "path": "/assistant", "use": "Movi AI via UI"},
    {"method": "GET", "path": "/bookings", "use": "Lista prenotazioni utente"},
    {"method": "GET", "path": "/bookings/<id>", "use": "Dettaglio prenotazione"},
    {"method": "GET", "path": "/rewards", "use": "Punti, tier, reward catalog"},
    {"method": "GET", "path": "/business", "use": "Vista partner / operations"},
    {"method": "GET", "path": "/settings", "use": "Impostazioni utente demo"},
    {"method": "POST", "path": "/settings", "use": "Salvataggio impostazioni utente demo"},
    {"method": "GET", "path": "/setup", "use": "API esterne e configurazione"},
    {"method": "GET", "path": "/health", "use": "Health check"},
    {"method": "GET", "path": "/api/info", "use": "Info build e roadmap"},
    {"method": "POST", "path": "/auth/register", "use": "Registrazione utente"},
    {"method": "POST", "path": "/auth/login", "use": "Login utente"},
    {"method": "POST", "path": "/auth/gym/register", "use": "Registrazione struttura"},
    {"method": "POST", "path": "/auth/gym/login", "use": "Login struttura"},
    {"method": "POST", "path": "/ai/recommend", "use": "Raccomandazione strutturata"},
    {"method": "POST", "path": "/ai/chat", "use": "Movi AI endpoint JSON"},
    {"method": "GET", "path": "/api/user/settings", "use": "Lettura impostazioni utente JSON"},
    {"method": "POST", "path": "/api/user/settings", "use": "Update impostazioni utente JSON"},
    {"method": "GET", "path": "/api/business/overview", "use": "Panoramica business JSON"},
]


def parse_user_id(value, default=1):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def get_banner():
    return {
        "text": request.args.get("banner"),
        "kind": request.args.get("banner_kind", "info"),
    }


def format_dt(value, fmt="%d %b · %H:%M"):
    if not value:
        return ""
    if isinstance(value, datetime):
        dt = value
    else:
        text = str(value).replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            return str(value)
    return dt.strftime(fmt)


def initials(name):
    parts = [part for part in (name or "").split() if part]
    return "".join(part[0].upper() for part in parts[:2]) or "M"


def goal_label(goal):
    mapping = {
        "movement": "Movimento",
        "fitness": "Fitness",
        "relax": "Relax",
        "recovery": "Recupero",
    }
    return mapping.get(goal, goal or "—")


def energy_label(value):
    mapping = {"low": "Bassa", "medium": "Media", "high": "Alta"}
    return mapping.get(value, value or "—")


def location_label(value):
    mapping = {"home": "Casa", "gym": "Palestra", "outdoor": "Outdoor", "any": "Ovunque"}
    return mapping.get(value, value or "—")


def render_page(template_name, **context):
    user_id = parse_user_id(request.args.get("user_id") or request.form.get("user_id"), 1)
    bundle = get_user_bundle(user_id)
    return render_template(
        template_name,
        roadmap=ROADMAP,
        sections=PRODUCT_SECTIONS,
        active_user_id=user_id,
        active_user=bundle["profile"],
        active_user_bundle=bundle,
        demo_profiles=get_demo_profiles(),
        banner=get_banner(),
        google_maps_api_key=os.getenv("GOOGLE_MAPS_API_KEY", "").strip(),
        mod_menu=build_mod_menu(user_id),
        **context,
    )


def build_mod_menu(user_id=1):
    conn = get_db()
    try:
        first_gym = conn.execute("SELECT id, name FROM gyms ORDER BY id ASC LIMIT 1").fetchone()
        first_slot = conn.execute("SELECT id FROM time_slots ORDER BY start_at ASC LIMIT 1").fetchone()
        first_booking = conn.execute(
            "SELECT id FROM bookings WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,),
        ).fetchone() or conn.execute("SELECT id FROM bookings ORDER BY created_at DESC LIMIT 1").fetchone()
    finally:
        conn.close()

    gym_id = request.args.get("gym_id", type=int) or (first_gym["id"] if first_gym else None)
    slot_id = first_slot["id"] if first_slot else None
    booking_id = first_booking["id"] if first_booking else None

    pages = [
        {"label": "Home", "hint": "dashboard", "href": url_for("dashboard", user_id=user_id)},
        {"label": "Onboarding", "hint": "primo ingresso", "href": url_for("onboarding", user_id=user_id)},
        {"label": "Avatar maker", "hint": "creazione personaggio", "href": url_for("avatar", user_id=user_id)},
        {"label": "Scopri", "hint": "catalogo attività", "href": url_for("discover", user_id=user_id)},
        {"label": "Coach", "hint": "assistant", "href": url_for("assistant_view", user_id=user_id)},
        {"label": "Prenotazioni", "hint": "booking list", "href": url_for("bookings_view", user_id=user_id)},
        {"label": "Premi", "hint": "loyalty", "href": url_for("rewards", user_id=user_id)},
        {"label": "Settings", "hint": "profilo e preferenze", "href": url_for("settings", user_id=user_id)},
        {"label": "Business", "hint": "area partner", "href": url_for("business", user_id=user_id, gym_id=gym_id) if gym_id else url_for("business", user_id=user_id)},
        {"label": "API setup", "hint": "integrazioni", "href": url_for("setup", user_id=user_id)},
    ]

    flows = [
        {"label": "Login utente", "hint": "auth user", "href": url_for("auth_user_page", user_id=user_id, mode="login")},
        {"label": "Registrazione utente", "hint": "signup", "href": url_for("auth_user_page", user_id=user_id, mode="register")},
        {"label": "Login partner", "hint": "auth gym", "href": url_for("auth_gym_page", user_id=user_id, mode="login")},
        {"label": "Registra centro", "hint": "partner signup", "href": url_for("auth_gym_page", user_id=user_id, mode="register")},
    ]

    if slot_id:
        flows.append({"label": "Checkout demo", "hint": f"slot {slot_id}", "href": url_for("checkout_view", slot_id=slot_id, user_id=user_id)})
    if booking_id:
        flows.append({"label": "Dettaglio prenotazione", "hint": f"booking {booking_id}", "href": url_for("booking_detail_view", booking_id=booking_id, user_id=user_id)})

    endpoints = [
        {"label": "/api/info", "hint": "build info", "href": url_for("info")},
        {"label": "/health", "hint": "healthcheck", "href": url_for("health")},
        {"label": "/api/user/settings", "hint": f"user_id={user_id}", "href": url_for("api.user_settings", user_id=user_id)},
        {"label": "/api/discover/map", "hint": f"user_id={user_id}", "href": url_for("api.discover_map", user_id=user_id)},
        {"label": "/api/business/overview", "hint": f"gym_id={gym_id or 1}", "href": url_for("api.business_overview", gym_id=gym_id or 1)},
    ]

    profiles = []
    for profile in get_demo_profiles(limit=8):
        first_name = (profile.get("name") or "Profilo").split()[0]
        profiles.append(
            {
                "label": first_name,
                "hint": profile.get("goal") or "user",
                "href": url_for("dashboard", user_id=profile["id"]),
                "selected": profile["id"] == user_id,
            }
        )

    sections = [
        {"title": "Pagine app", "items": pages},
        {"title": "Accessi e flow", "items": flows},
        {"title": "Endpoint utili", "items": endpoints},
    ]

    return {
        "sections": sections,
        "profiles": profiles,
        "credentials": {"username": "LIN", "password": "PSW"},
        "gym_id": gym_id,
        "slot_id": slot_id,
        "booking_id": booking_id,
        "console_href": url_for("mod_menu", user_id=user_id),
        "business_href": url_for("business", user_id=user_id, gym_id=gym_id) if gym_id else url_for("business", user_id=user_id),
    }


def generate_ai_preview(user_id, user_message):
    payload, _status = process_chat_request(
        user_id=user_id,
        user_message=user_message,
        persist=True,
    )

    if payload.get("error"):
        return {"error": payload["error"]}

    return {
        "intent": payload.get("intent"),
        "activity": payload.get("activity"),
        "ai_response": payload.get("ai_response"),
        "alternatives": payload.get("alternatives", []),
        "context": payload.get("debug", {}).get("context"),
        "recommendation": payload.get("recommendation", {}),
    }


def create_app():

    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False
    app.secret_key = os.getenv("SECRET_KEY", "movitae-demo-secret")

    app.jinja_env.filters["dt"] = format_dt
    app.jinja_env.filters["goal_label"] = goal_label
    app.jinja_env.filters["energy_label"] = energy_label
    app.jinja_env.filters["location_label"] = location_label
    app.jinja_env.filters["initials"] = initials

    app.register_blueprint(api)
    app.register_blueprint(chat_bp, url_prefix="/ai")
    app.register_blueprint(auth_bp, url_prefix="/auth")

    @app.route("/", methods=["GET"])
    def dashboard():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_dashboard_data(user_id)
        return render_page("dashboard.html", page="dashboard", data=data)

    
    @app.route("/onboarding", methods=["GET", "POST"])
    def onboarding():
        user_id = parse_user_id(request.args.get("user_id") or request.form.get("user_id"), 1)
        if request.method == "POST":
            current_step = request.form.get("current_step") or "welcome_1"
            action = request.form.get("action") or "next"
            order = [step["key"] for step in get_onboarding_steps()]
            idx = order.index(current_step) if current_step in order else 0
            target = current_step
            if current_step in {"profile", "identity", "ready"}:
                save_onboarding_step(
                    user_id,
                    current_step,
                    {
                        "age": request.form.get("age"),
                        "available_time": request.form.get("available_time"),
                        "activities": request.form.getlist("activities"),
                        "goal": request.form.get("goal"),
                        "permissions_map": request.form.get("permissions_map"),
                        "permissions_notifications": request.form.get("permissions_notifications"),
                        "commitment_signed": request.form.get("commitment_signed"),
                    },
                )
            if current_step == "account":
                target = "profile"
            elif current_step == "magic":
                target = "identity"
            elif action == "back":
                target = order[max(0, idx - 1)]
            else:
                target = order[min(len(order) - 1, idx + 1)]
            save_onboarding_step(user_id, target, {})
            if target == "avatar" and request.form.get("finish_to_avatar") == "1":
                return redirect(url_for("avatar", user_id=user_id, from_onboarding=1))
            return redirect(url_for("onboarding", user_id=user_id, step=target))

        requested_step = request.args.get("step")
        data = get_onboarding_data(user_id)
        step_order = data["step_order"]
        step = requested_step if requested_step in step_order else data["current_step"]
        return render_page(
            "onboarding.html",
            page="onboarding",
            data=data,
            step=step,
            public_page=True,
            show_nav=False,
            show_profile_switch=False,
            show_mod_menu=False,
            show_top_actions=False,
        )

    @app.route("/discover", methods=["GET"])

    def discover():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        goal = request.args.get("goal") or None
        search = (request.args.get("q") or "").strip()
        data = get_discover_data(user_id, goal=goal)
        if search:
            needle = search.lower()
            filtered = []
            for slot in data.get("slots", []):
                haystack = " ".join([
                    str(slot.get("activity_name", "")),
                    str(slot.get("gym_name", "")),
                    str(slot.get("city", "")),
                    str(slot.get("goal", "")),
                ]).lower()
                if needle in haystack:
                    filtered.append(slot)
            data["slots"] = filtered
        data["search_query"] = search
        return render_page("discover.html", page="discover", data=data)


    @app.route("/gyms/<int:gym_id>", methods=["GET"])
    def gym_detail(gym_id):
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_gym_detail(gym_id, user_id=user_id)
        if not data.get("gym"):
            return redirect(url_for("discover", user_id=user_id))
        return render_page("gym_detail.html", page="discover", data=data)

    @app.route("/assistant", methods=["GET"])
    def assistant_view():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_dashboard_data(user_id)
        return render_page("assistant.html", page="assistant", data=data, ai_preview=None)

    @app.route("/assistant", methods=["POST"])
    def assistant_submit():
        user_id = parse_user_id(request.form.get("user_id"), 1)
        user_message = (request.form.get("message") or "").strip()
        ai_preview = generate_ai_preview(user_id, user_message)
        data = get_dashboard_data(user_id)
        return render_page("assistant.html", page="assistant", data=data, ai_preview=ai_preview)

    @app.route("/bookings", methods=["GET"])
    def bookings_view():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_bookings_data(user_id)
        return render_page("bookings.html", page="bookings", data=data)

    @app.route("/bookings/<int:booking_id>", methods=["GET"])
    def booking_detail_view(booking_id):
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_booking_detail(user_id, booking_id)
        if not data.get("booking"):
            return redirect(
                url_for(
                    "bookings_view",
                    user_id=user_id,
                    banner="Prenotazione non trovata.",
                    banner_kind="error",
                )
            )
        return render_page("booking_detail.html", page="bookings", data=data)


    @app.route("/checkout/<int:slot_id>", methods=["GET"])
    def checkout_view(slot_id):
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_checkout_data(user_id, slot_id)
        if not data.get("slot"):
            return redirect(
                url_for(
                    "discover",
                    user_id=user_id,
                    banner="Slot non trovato.",
                    banner_kind="error",
                )
            )
        return render_page("checkout.html", page="discover", data=data)

    @app.route("/checkout/<int:slot_id>", methods=["POST"])
    def checkout_submit(slot_id):
        user_id = parse_user_id(request.form.get("user_id"), 1)
        payment_payload = {
            "payment_method": request.form.get("payment_method"),
            "cardholder_name": request.form.get("cardholder_name"),
            "card_number": request.form.get("card_number"),
            "expiry": request.form.get("expiry"),
            "cvv": request.form.get("cvv"),
            "terms_accepted": request.form.get("terms_accepted"),
            "payment_confirmed": request.form.get("payment_confirmed"),
        }
        result = create_booking(user_id, slot_id, payment_payload=payment_payload)
        if result.get("ok") and result.get("booking_id"):
            return redirect(
                url_for(
                    "booking_detail_view",
                    booking_id=result["booking_id"],
                    user_id=user_id,
                    banner=f"{result['message']} OTP {result.get('otp_code', '')}",
                    banner_kind="success",
                )
            )
        return redirect(
            url_for(
                "checkout_view",
                slot_id=slot_id,
                user_id=user_id,
                banner=result["message"],
                banner_kind="error",
            )
        )

    @app.route("/rewards", methods=["GET"])
    def rewards():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        data = get_rewards_data(user_id)
        return render_page("rewards.html", page="rewards", data=data)

    @app.route("/business", methods=["GET"])
    def business():
        gym_id = request.args.get("gym_id", type=int)
        data = get_business_data()
        data["active_gym_id"] = gym_id
        if gym_id:
            matches = [gym for gym in data.get("gyms", []) if gym["id"] == gym_id]
            data["active_gym"] = matches[0] if matches else None
        else:
            data["active_gym"] = data.get("gyms", [None])[0] if data.get("gyms") else None
        return render_page("business.html", page="business", data=data)

    @app.route("/settings", methods=["GET"])
    def settings():
        user_id = parse_user_id(request.args.get("user_id"), 1)
        return render_page("settings.html", page="settings", data=get_settings_data(user_id))

    @app.route("/settings", methods=["POST"])
    def settings_submit():
        user_id = parse_user_id(request.form.get("user_id"), 1)
        payload = {
            "name": request.form.get("name"),
            "age": request.form.get("age"),
            "energy_level": request.form.get("energy_level"),
            "stress_level": request.form.get("stress_level"),
            "goal": request.form.get("goal"),
            "fitness_level": request.form.get("fitness_level"),
            "available_time": request.form.get("available_time"),
            "preferred_time": request.form.get("preferred_time"),
            "location_type": request.form.get("location_type"),
            "location_label": request.form.get("location_label"),
            "latitude": request.form.get("latitude"),
            "longitude": request.form.get("longitude"),
            "indoor_preference": request.form.get("indoor_preference"),
            "social_preference": request.form.get("social_preference"),
            "mood": request.form.get("mood"),
            "preferred_intensity": request.form.get("preferred_intensity"),
            "preferred_duration": request.form.get("preferred_duration"),
            "preferred_activity_type": request.form.get("preferred_activity_type"),
        }
        result = update_user_settings(user_id, payload)
        return redirect(
            url_for(
                "settings",
                user_id=user_id,
                banner=result["message"],
                banner_kind="success" if result["ok"] else "error",
            )
        )


    @app.route("/avatar", methods=["GET", "POST"])
    def avatar():
        user_id = parse_user_id(request.args.get("user_id") or request.form.get("user_id"), 1)
        if request.method == "POST":
            result = update_avatar_profile(
                user_id,
                {
                    "avatar_style": request.form.get("avatar_style"),
                    "avatar_color": request.form.get("avatar_color"),
                    "avatar_accessory": request.form.get("avatar_accessory"),
                    "avatar_skin_tone": request.form.get("avatar_skin_tone"),
                    "avatar_hair_style": request.form.get("avatar_hair_style"),
                    "avatar_hair_color": request.form.get("avatar_hair_color"),
                    "avatar_eye_style": request.form.get("avatar_eye_style"),
                    "avatar_eyewear": request.form.get("avatar_eyewear"),
                    "avatar_background": request.form.get("avatar_background"),
                    "avatar_motto": request.form.get("avatar_motto"),
                },
            )
            next_step = request.form.get("next_step") or "settings"
            if next_step == "onboarding_done":
                save_onboarding_step(user_id, "avatar", {"commitment_signed": 1})
                return redirect(url_for("dashboard", user_id=user_id, banner="Avatar salvato e onboarding completato.", banner_kind="success"))
            target_endpoint = "settings" if next_step == "settings" else "dashboard"
            return redirect(
                url_for(
                    target_endpoint,
                    user_id=user_id,
                    banner=result["message"],
                    banner_kind="success" if result["ok"] else "error",
                )
            )
        return render_page("avatar.html", page="onboarding", data=get_avatar_data(user_id))

    @app.route("/auth/user", methods=["GET", "POST"])
    def auth_user_page():
        if request.method == "POST":
            mode = request.form.get("mode", "login")
            payload = {
                "name": request.form.get("name"),
                "email": request.form.get("email"),
                "password": request.form.get("password"),
                "goal": request.form.get("goal"),
                "available_time": request.form.get("available_time"),
                "energy_level": request.form.get("energy_level"),
                "stress_level": request.form.get("stress_level"),
                "location_type": request.form.get("location_type"),
            }
            if mode == "register":
                result, status = create_user_account(payload)
                if result["ok"]:
                    return redirect(url_for("onboarding", user_id=result["user_id"], banner=result["message"], banner_kind="success"))
                return render_page("auth_user.html", page="auth", auth_mode=mode, auth_error=result["message"], public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)
            result, status = authenticate_user_account(payload["email"], payload["password"])
            if result["ok"]:
                return redirect(url_for("dashboard", user_id=result["user_id"], banner=result["message"], banner_kind="success"))
            return render_page("auth_user.html", page="auth", auth_mode=mode, auth_error=result["message"], public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)
        return render_page("auth_user.html", page="auth", auth_mode=request.args.get("mode", "login"), public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)

    @app.route("/auth/gym", methods=["GET", "POST"])
    def auth_gym_page():
        if request.method == "POST":
            mode = request.form.get("mode", "login")
            payload = {
                "name": request.form.get("name"),
                "email": request.form.get("email"),
                "password": request.form.get("password"),
                "address": request.form.get("address"),
                "city": request.form.get("city"),
                "latitude": request.form.get("latitude"),
                "longitude": request.form.get("longitude"),
            }
            if mode == "register":
                result, status = create_gym_account(payload)
                if result["ok"]:
                    return redirect(url_for("business", user_id=parse_user_id(request.form.get("user_id"), 1), gym_id=result["gym_id"], banner=result["message"], banner_kind="success"))
                return render_page("auth_gym.html", page="auth", auth_mode=mode, auth_error=result["message"], public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)
            result, status = authenticate_gym_account(payload["email"], payload["password"])
            if result["ok"]:
                return redirect(url_for("business", user_id=parse_user_id(request.form.get("user_id"), 1), gym_id=result["gym_id"], banner=result["message"], banner_kind="success"))
            return render_page("auth_gym.html", page="auth", auth_mode=mode, auth_error=result["message"], public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)
        return render_page("auth_gym.html", page="auth", auth_mode=request.args.get("mode", "login"), public_page=True, show_nav=False, show_profile_switch=False, show_top_actions=False)

    @app.route("/mod", methods=["GET"])
    def mod_menu():
        return render_page("mod_menu.html", page="mod", show_nav=False)

    @app.route("/setup", methods=["GET"])
    def setup():
        return render_page(
            "setup.html",
            page="setup",
            api_catalog=API_CATALOG,
            endpoints=INTERNAL_ENDPOINTS,
        )

    @app.route("/demo/book/<int:slot_id>", methods=["POST"])
    def book_slot(slot_id):
        user_id = parse_user_id(request.form.get("user_id"), 1)
        return redirect(url_for("checkout_view", slot_id=slot_id, user_id=user_id))

    @app.route("/bookings/<int:booking_id>/otp/regenerate", methods=["POST"])
    def booking_regenerate_otp(booking_id):
        user_id = parse_user_id(request.form.get("user_id"), 1)
        result = regenerate_booking_otp(user_id, booking_id)
        return redirect(
            url_for(
                "booking_detail_view",
                booking_id=booking_id,
                user_id=user_id,
                banner=result["message"],
                banner_kind="success" if result["ok"] else "error",
            )
        )

    @app.route("/business/checkin", methods=["POST"])
    def business_checkin():
        gym_id = request.form.get("gym_id", type=int)
        user_id = parse_user_id(request.form.get("user_id"), 1)
        result = verify_booking_otp(gym_id, request.form.get("otp_code"))
        return redirect(
            url_for(
                "business",
                user_id=user_id,
                gym_id=gym_id or "",
                banner=result["message"],
                banner_kind="success" if result["ok"] else "error",
            )
        )

    @app.route("/demo/mission/<int:user_mission_id>/complete", methods=["POST"])
    def finish_mission(user_mission_id):
        user_id = parse_user_id(request.form.get("user_id"), 1)
        result = complete_mission(user_id, user_mission_id)
        return redirect(
            url_for(
                "dashboard",
                user_id=user_id,
                banner=result["message"],
                banner_kind="success" if result["ok"] else "error",
            )
        )

    @app.route("/api/info", methods=["GET"])
    def info():
        return jsonify(
            {
                "status": "Movitae demo running",
                "version": "3.0",
                "modules": ["ui", "ai", "auth", "demo-booking", "rewards", "mobile-user-ui"],
                "roadmap": ROADMAP,
                "sections": [section["label"] for section in PRODUCT_SECTIONS],
            }
        )

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "app": "movitae-demo", "version": "3.0"})

    return app


if __name__ == "__main__":
    app = create_app()
    print("\nMovitae demo avviata")
    print("http://127.0.0.1:5000\n")
    print(app.url_map)
    app.run(debug=True)
