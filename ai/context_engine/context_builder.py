from utils.db import get_db
from services.weather_service import get_weather
from services.location_service import find_nearby_gyms


def build_context(profile):
    lat = profile.get("latitude")
    lon = profile.get("longitude")

    weather_data = get_weather(lat, lon) or {}

    conn = get_db()
    try:
        gyms = conn.execute("SELECT * FROM gyms").fetchall()
    finally:
        conn.close()

    nearby_gyms = find_nearby_gyms(lat, lon, gyms) if lat is not None and lon is not None else []

    preferred_location = profile.get("location_type") or "home"
    if preferred_location and preferred_location != "any":
        location_type = preferred_location
    elif lat is not None and lon is not None:
        location_type = "gym" if nearby_gyms else "outdoor"
    else:
        location_type = "home"

    return {
        "user": {
            "energy": profile.get("energy_level", "medium"),
            "stress": profile.get("stress_level", "medium"),
            "goal": profile.get("goal", "movement"),
            "location": location_type,
            "time": profile.get("available_time", 20),
        },
        "environment": {
            "weather": weather_data.get("weather", "unknown"),
            "temperature": weather_data.get("temperature", 20),
        },
        "gps": {"lat": lat, "lon": lon},
        "nearby_gyms": nearby_gyms[:3],
    }
