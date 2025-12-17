import requests
from django.conf import settings

def fetch_weather_from_api(city: str) -> dict:
    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={
            "q": city,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric"
        },
        timeout=5
    )
    response.raise_for_status()
    return response.json()
