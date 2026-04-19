import requests
from datetime import datetime

def fetch_current_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=53.48"
        "&longitude=-2.24"
        "&current=temperature_2m,wind_speed_10m"
        "&timezone=Europe/London"
    )

    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    temperature = current["temperature_2m"]
    wind_speed = current["wind_speed_10m"]

    now = datetime.now()
    hour_of_day = now.hour
    is_weekend = 1 if now.weekday() >= 5 else 0
    demand = 30000 + abs(hour_of_day - 12) * 500

    return {
        "temperature": temperature,
        "wind_speed": wind_speed,
        "hour_of_day": hour_of_day,
        "is_weekend": is_weekend,
        "demand": demand,
        "fetched_at": now.isoformat()
    }