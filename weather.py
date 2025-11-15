import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")

def get_weather_summary(city: str) -> str:
    """
    Get a short weather summary for a given city using OpenWeatherMap.
    Returns a friendly error if API key is missing or city is invalid.
    """
    if not API_KEY:
        return "⚠️ Weather API key not configured. Please add WEATHER_API_KEY to your .env file."

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": API_KEY, "units": "metric"}
        r = requests.get(url, params=params, timeout=8)

        # Handle city not found
        if r.status_code == 404:
            return f"⚠️ City '{city}' not found. Please check the spelling."

        # Handle invalid key or other server errors
        if r.status_code == 401:
            return "❌ Invalid or expired WEATHER_API_KEY. Please verify your API key."

        r.raise_for_status()

        data = r.json()
        name = data.get("name", city)
        weather = data["weather"][0]["description"].capitalize()
        temp = data["main"]["temp"]
        feels = data["main"].get("feels_like")

        return f"🌤️ Weather in {name}: {weather}. Temperature {temp}°C, feels like {feels}°C."

    except requests.Timeout:
        return "⏳ The weather service took too long to respond. Please try again later."
    except requests.RequestException as e:
        return f"❌ Weather lookup failed: {e}"
    except Exception as e:
        return f"⚠️ Unexpected error: {e}"
