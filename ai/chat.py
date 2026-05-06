from flask import Blueprint, request, jsonify

from ai.context_engine.context_builder import build_context
from ai.context_engine.decision_engine import filter_activities, rank_activities
from services.openai_service import generate_ai_response, detect_intent
from services.memory_service import save_message, get_last_messages
from utils.db import get_db

chat_bp = Blueprint("chat", __name__)


def process_chat_request(user_id, user_message="", latitude=None, longitude=None, persist=True):
    user_message = (user_message or "").strip()

    conn = get_db()
    try:
        profile = conn.execute(
            "SELECT * FROM user_profiles WHERE user_id = ?",
            (user_id,),
        ).fetchone()

        if not profile:
            return {"error": "User not found"}, 404

        profile_dict = dict(profile)
        if latitude is not None:
            profile_dict["latitude"] = latitude
        if longitude is not None:
            profile_dict["longitude"] = longitude

        context = build_context(profile_dict)
        memory = get_last_messages(user_id)
        intent = detect_intent(user_message, memory)

        selected = None
        alternatives = []
        filtered_count = 0
        total_activities = 0

        if intent in {"activity_recommendation", "followup_on_previous_activity"}:
            activities = conn.execute("SELECT * FROM activities").fetchall()
            total_activities = len(activities)

            if activities:
                filtered = filter_activities(activities, context)
                filtered_count = len(filtered)
                ranked = rank_activities(filtered or activities, context)

                if ranked:
                    selected = dict(ranked[0])
                    alternatives = [dict(a) for a in ranked[1:3]]

        recommendation = {
            "selected": selected,
            "alternatives": alternatives,
        }

        ai_text = generate_ai_response(
            user_message=user_message,
            intent=intent,
            context=context,
            memory=memory,
            recommendation=recommendation,
        )

        if persist:
            try:
                save_message(
                    user_id,
                    "user",
                    user_message if user_message else "messaggio vuoto",
                )
                save_message(user_id, "assistant", ai_text)
            except Exception:
                pass

            conn.execute(
                """
                INSERT INTO ai_logs (user_id, context, filtered_count, selected_activity)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    str(context),
                    filtered_count,
                    selected["id"] if selected else None,
                ),
            )
            conn.commit()

        return {
            "ok": True,
            "intent": intent,
            "activity": selected["name"] if selected else None,
            "ai_response": ai_text,
            "alternatives": [a["name"] for a in alternatives],
            "recommendation": recommendation,
            "debug": {
                "context": context,
                "memory_used": len(memory),
                "filtered": filtered_count,
                "total": total_activities,
            },
        }, 200
    finally:
        conn.close()


@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}

    user_id = data.get("user_id")
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    user_message = data.get("message")

    if not user_id:
        return jsonify({"error": "user_id required"}), 400

    payload, status_code = process_chat_request(
        user_id=user_id,
        user_message=user_message,
        latitude=latitude,
        longitude=longitude,
        persist=True,
    )
    return jsonify(payload), status_code
