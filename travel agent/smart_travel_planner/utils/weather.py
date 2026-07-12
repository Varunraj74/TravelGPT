"""
Weather utility — fetches weather data via Open-Meteo (free, no key needed)
and falls back to simulated seasonal data when unavailable.
"""
import math
import random
import logging
from datetime import datetime

import requests

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Geocoding + weather via Open-Meteo (free, no API key)
# ──────────────────────────────────────────────────────────────────────────────

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def _geocode(city: str) -> tuple[float, float] | None:
    """Return (latitude, longitude) for a city name."""
    try:
        resp = requests.get(GEOCODE_URL, params={"name": city, "count": 1, "language": "en"}, timeout=5)
        data = resp.json()
        if data.get("results"):
            r = data["results"][0]
            return r["latitude"], r["longitude"]
    except Exception as exc:
        logger.warning("Geocoding failed for %s: %s", city, exc)
    return None


def _fetch_forecast(lat: float, lon: float, start_date: str, end_date: str) -> dict | None:
    """Fetch daily forecast from Open-Meteo."""
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
            "start_date": start_date,
            "end_date": end_date,
            "timezone": "auto",
        }
        resp = requests.get(WEATHER_URL, params=params, timeout=8)
        return resp.json()
    except Exception as exc:
        logger.warning("Weather fetch failed: %s", exc)
    return None


# WMO weather interpretation codes → description
WMO_CODES: dict = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    51: ("Light Drizzle", "🌦️"),
    61: ("Light Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    71: ("Light Snow", "🌨️"),
    80: ("Rain Showers", "🌦️"),
    95: ("Thunderstorm", "⛈️"),
}


def _wmo_description(code: int) -> tuple[str, str]:
    for key in sorted(WMO_CODES.keys(), reverse=True):
        if code >= key:
            return WMO_CODES[key]
    return ("Unknown", "🌡️")


# ──────────────────────────────────────────────────────────────────────────────
# Simulated / fallback weather
# ──────────────────────────────────────────────────────────────────────────────

_SEASON_WEATHER: dict = {
    "winter": {"temp_max": 8, "temp_min": 2, "description": "Cold & Dry", "icon": "❄️"},
    "spring": {"temp_max": 20, "temp_min": 12, "description": "Mild & Pleasant", "icon": "🌸"},
    "summer": {"temp_max": 32, "temp_min": 22, "description": "Hot & Sunny", "icon": "☀️"},
    "autumn": {"temp_max": 18, "temp_min": 10, "description": "Cool & Breezy", "icon": "🍂"},
}


def _get_season(month: int) -> str:
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def get_weather(destination: str, start_date: str, end_date: str) -> dict:
    """
    Return weather info for a destination and date range.
    Tries Open-Meteo first; falls back to simulated seasonal data.
    """
    # Try live weather
    coords = _geocode(destination)
    if coords:
        lat, lon = coords
        data = _fetch_forecast(lat, lon, start_date, end_date)
        if data and "daily" in data:
            daily = data["daily"]
            dates = daily.get("time", [])
            max_temps = daily.get("temperature_2m_max", [])
            min_temps = daily.get("temperature_2m_min", [])
            precip = daily.get("precipitation_sum", [])
            codes = daily.get("weathercode", [])

            days = []
            for i, date in enumerate(dates[:7]):  # cap at 7 days
                code = int(codes[i]) if i < len(codes) else 0
                desc, icon = _wmo_description(code)
                days.append({
                    "date": date,
                    "max_temp": round(max_temps[i], 1) if i < len(max_temps) else "N/A",
                    "min_temp": round(min_temps[i], 1) if i < len(min_temps) else "N/A",
                    "precipitation": round(precip[i], 1) if i < len(precip) else 0,
                    "description": desc,
                    "icon": icon,
                })

            avg_max = round(sum(d["max_temp"] for d in days if isinstance(d["max_temp"], float)) / max(len(days), 1), 1)
            avg_min = round(sum(d["min_temp"] for d in days if isinstance(d["min_temp"], float)) / max(len(days), 1), 1)

            return {
                "source": "live",
                "destination": destination,
                "avg_max_temp": avg_max,
                "avg_min_temp": avg_min,
                "daily": days,
                "summary": f"Average {avg_min}°C – {avg_max}°C",
            }

    # Fallback: seasonal simulation
    try:
        month = datetime.strptime(start_date, "%Y-%m-%d").month
    except Exception:
        month = datetime.now().month

    season = _get_season(month)
    s = _SEASON_WEATHER[season]
    temp_max = s["temp_max"] + random.randint(-3, 3)
    temp_min = s["temp_min"] + random.randint(-2, 2)

    try:
        from datetime import date, timedelta
        sd = datetime.strptime(start_date, "%Y-%m-%d").date()
        ed = datetime.strptime(end_date, "%Y-%m-%d").date()
        delta = (ed - sd).days + 1
    except Exception:
        delta = 5

    days = []
    for i in range(min(delta, 7)):
        variation = random.randint(-2, 2)
        days.append({
            "date": (datetime.strptime(start_date, "%Y-%m-%d") if True else None).strftime("%Y-%m-%d")
                    if False else start_date,
            "max_temp": temp_max + variation,
            "min_temp": temp_min + variation,
            "precipitation": random.randint(0, 5),
            "description": s["description"],
            "icon": s["icon"],
        })

    return {
        "source": "simulated",
        "destination": destination,
        "season": season.capitalize(),
        "avg_max_temp": temp_max,
        "avg_min_temp": temp_min,
        "daily": days,
        "summary": f"Expected {temp_min}°C – {temp_max}°C ({season.capitalize()})",
        "note": "Simulated forecast — live data unavailable for these dates",
    }
