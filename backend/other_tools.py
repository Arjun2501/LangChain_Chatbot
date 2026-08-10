from datetime import datetime
from zoneinfo import ZoneInfo

import requests

from langchain.tools import tool


# =====================================================
# CURRENT TIME
# =====================================================

@tool
def current_time(city: str) -> str:
    """Get the current local time for a city."""

    city_timezones = {
        "chennai": "Asia/Kolkata",
        "mumbai": "Asia/Kolkata",
        "delhi": "Asia/Kolkata",
        "bangalore": "Asia/Kolkata",
        "bengaluru": "Asia/Kolkata",
        "hyderabad": "Asia/Kolkata",
        "kolkata": "Asia/Kolkata",
        "pune": "Asia/Kolkata",

        "london": "Europe/London",

        "new york": "America/New_York",

        "los angeles": "America/Los_Angeles",

        "tokyo": "Asia/Tokyo",

        "singapore": "Asia/Singapore",

        "dubai": "Asia/Dubai",

        "sydney": "Australia/Sydney",
    }

    city_name = city.lower().strip()

    timezone = city_timezones.get(city_name)

    if not timezone:
        return (
            f"Sorry, timezone information for "
            f"{city} is not available."
        )

    now = datetime.now(
        ZoneInfo(timezone)
    )

    return (
        f"Current time in {city.title()} is "
        f"{now.strftime('%I:%M:%S %p')} "
        f"on {now.strftime('%d %B %Y')}."
    )


# =====================================================
# WEATHER
# =====================================================

@tool
def weather(city: str) -> str:
    """Get the current weather for a city."""

    try:

        # ---------------------------------------------
        # Find city
        # ---------------------------------------------

        geocoding_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
        )

        response = requests.get(
            geocoding_url,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=10,
        )

        response.raise_for_status()

        data = response.json()

        if not data.get("results"):
            return f"City '{city}' was not found."

        location = data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        city_name = location.get(
            "name",
            city
        )

        country = location.get(
            "country",
            ""
        )

        # ---------------------------------------------
        # Get weather
        # ---------------------------------------------

        weather_url = (
            "https://api.open-meteo.com/v1/forecast"
        )

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=10,
        )

        weather_response.raise_for_status()

        weather_data = weather_response.json()

        current = weather_data["current"]

        temperature = current.get(
            "temperature_2m"
        )

        feels_like = current.get(
            "apparent_temperature"
        )

        humidity = current.get(
            "relative_humidity_2m"
        )

        wind_speed = current.get(
            "wind_speed_10m"
        )

        weather_code = current.get(
            "weather_code"
        )

        description = get_weather_description(
            weather_code
        )

        return (
            f"Current weather in "
            f"{city_name}, {country}: "
            f"{description}. "
            f"Temperature: {temperature}°C. "
            f"Feels like: {feels_like}°C. "
            f"Humidity: {humidity}%. "
            f"Wind speed: {wind_speed} km/h."
        )

    except requests.RequestException as e:

        return (
            f"Unable to get weather information: {str(e)}"
        )

    except Exception as e:

        return (
            f"Weather tool error: {str(e)}"
        )


# =====================================================
# WEATHER DESCRIPTION
# =====================================================

def get_weather_description(code):
    """Convert Open-Meteo weather code into text."""

    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }

    return weather_codes.get(
        code,
        "Unknown weather conditions"
    )


# =====================================================
# OTHER TOOLS
# =====================================================

OTHER_TOOLS = [
    current_time,
    weather,
]