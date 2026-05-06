from flask import Blueprint, request, jsonify

from ai.context_engine.decision_engine import get_activity_recommendation
from ai.context_engine.context_builder import build_context
from gym.activities import get_all_activities
from utils.db import get_db
from services.demo_repository import get_business_data, get_discover_data, get_settings_data, update_user_settings

api = Blueprint("api", __name__)


def load_profile_from_payload(data):
    user_id = data.get("user_id")
    if not user_id:
        return data

    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM user_profiles WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row:
            return None

        profile = dict(row)
        if data.get("latitude") is not None:
            profile["latitude"] = data["latitude"]
        if data.get("longitude") is not None:
            profile["longitude"] = data["longitude"]
        return profile
    finally:
        conn.close()


@api.route("/ai/recommend", methods=["POST"])
def recommend():
    try:
        data = request.get_json() or {}
        profile = load_profile_from_payload(data)

        if profile is None:
            return jsonify({"error": "User not found"}), 404

        context = build_context(profile)
        activities = get_all_activities()

        if not activities:
            return jsonify({"error": "No activities available"}), 404

        result = get_activity_recommendation(context, activities)
        result["debug"] = {
            "user_location": context["user"]["location"],
            "nearby_gyms": len(context["nearby_gyms"]),
            "total_activities": len(activities),
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api.route("/api/user/settings", methods=["GET"])
def user_settings():
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return jsonify({"error": "user_id required"}), 400

    data = get_settings_data(user_id)
    if not data.get("profile"):
        return jsonify({"error": "User not found"}), 404

    return jsonify(
        {
            "user": data["user"],
            "profile": data["profile"],
            "preferences": data["preferences"],
            "options": data["options"],
            "points": data["points"],
            "current_tier": data["current_tier"],
            "next_tier": data["next_tier"],
        }
    )


@api.route("/api/user/settings", methods=["POST"])
def update_settings():
    data = request.get_json() or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id required"}), 400

    result = update_user_settings(user_id, data)
    status_code = 200 if result["ok"] else 404
    return jsonify(result), status_code


@api.route("/api/business/overview", methods=["GET"])
def business_overview():
    gym_id = request.args.get("gym_id", type=int)
    data = get_business_data()

    if gym_id:
        gyms = [gym for gym in data["gyms"] if gym["id"] == gym_id]
        bookings = [row for row in data["recent_bookings"] if row.get("gym_name") == (gyms[0]["name"] if gyms else None)]
        return jsonify({"gyms": gyms, "recent_bookings": bookings})

    return jsonify(data)



@api.route("/api/discover/map", methods=["GET"])
def discover_map():
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return jsonify({"error": "user_id required"}), 400

    goal = request.args.get("goal") or None
    data = get_discover_data(user_id, goal=goal)
    profile = data.get("profile") or {}
    user_position = None
    if profile.get("latitude") is not None and profile.get("longitude") is not None:
        user_position = {
            "lat": profile["latitude"],
            "lng": profile["longitude"],
            "label": profile.get("name") or data.get("user", {}).get("name") or "La tua posizione",
        }

    gyms = []
    slots_by_gym = {}
    for slot in data.get("slots", []):
        slots_by_gym.setdefault(slot["gym_id"], []).append(slot)

    for gym in data.get("gyms", []):
        if gym.get("latitude") is None or gym.get("longitude") is None:
            continue
        related_slots = slots_by_gym.get(gym["id"], [])
        gyms.append(
            {
                "id": gym["id"],
                "name": gym["name"],
                "address": gym.get("address"),
                "city": gym.get("city"),
                "lat": gym["latitude"],
                "lng": gym["longitude"],
                "slot_count": gym.get("slot_count", 0),
                "activity_count": gym.get("activity_count", 0),
                "detail_url": f"/gyms/{gym['id']}?user_id={user_id}",
                "maps_url": f"https://www.google.com/maps/search/?api=1&query={gym['latitude']},{gym['longitude']}",
                "goals": sorted({slot.get("goal") for slot in related_slots if slot.get("goal")}),
                "available_slots": [
                    {
                        "id": slot["id"],
                        "activity_name": slot["activity_name"],
                        "start_at": slot["start_at"],
                        "price_eur": slot["price_eur"],
                        "available_spots": slot["available_spots"],
                    }
                    for slot in related_slots[:3]
                ],
            }
        )

    return jsonify(
        {
            "user": user_position,
            "gyms": gyms,
            "selected_goal": data.get("selected_goal"),
            "total_slots": len(data.get("slots", [])),
        }
    )
