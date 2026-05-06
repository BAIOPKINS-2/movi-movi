import os
import requests

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def normalize_weather(weather_main):
    mapping = {
        "Clear": "sunny",
        "Clouds": "cloudy",
        "Rain": "rain",
        "Drizzle": "rain",
        "Thunderstorm": "storm",
        "Snow": "snow",
        "Mist": "fog",
        "Fog": "fog",
    }
    return mapping.get(weather_main, "unknown")


def get_weather(lat, lon):
    """Return normalized weather info. Falls back safely if GPS or API key is missing."""
    if lat is None or lon is None or not API_KEY:
        return {"weather": "unknown", "temperature": 20}

    try:
        response = requests.get(
            BASE_URL,
            params={"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()

        weather_main = data.get("weather", [{}])[0].get("main", "")
        temperature = data.get("main", {}).get("temp", 20)

        return {
            "weather": normalize_weather(weather_main),
            "temperature": round(float(temperature), 1),
        }
    except Exception:
        return {"weather": "unknown", "temperature": 20}
