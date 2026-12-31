"""Data layer: everything that talks to the Open-Meteo API (free, no API key)."""
import datetime as dt

import pandas as pd
import requests

DAILY = {
    "temperature_2m_max": "tmax",
    "temperature_2m_min": "tmin",
    "temperature_2m_mean": "temp",
    "relative_humidity_2m_mean": "humidity",
    "wind_speed_10m_max": "wind",
    "pressure_msl_mean": "pressure",
    "precipitation_sum": "rain",
    "weather_code": "code",
}
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _get(url, params):
    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    return response.json()


def find_city(name):
    data = _get("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 1})
    if not data.get("results"):
        raise ValueError(f"City not found: {name}")
    return data["results"][0]


def search_cities(text, count=8):
    """Suggestions for the search box: a list of (label, place) pairs."""
    data = _get("https://geocoding-api.open-meteo.com/v1/search", {"name": text, "count": count})
    return [(", ".join(dict.fromkeys(x for x in (r["name"], r.get("admin1"), r.get("country")) if x)), r)
            for r in data.get("results", [])]


def _daily_frame(data):
    frame = pd.DataFrame(data["daily"]).rename(columns=DAILY)
    frame["date"] = pd.to_datetime(frame.pop("time"))
    return frame.set_index("date").astype(float).dropna()


def _where(latitude, longitude):
    return {"latitude": latitude, "longitude": longitude, "timezone": "auto"}


def history(latitude, longitude, years=10):
    """Past daily weather from the Open-Meteo archive (used for training)."""
    end = dt.date.today() - dt.timedelta(days=7)  # the archive lags by a few days
    start = end - dt.timedelta(days=365 * years)
    return _daily_frame(_get("https://archive-api.open-meteo.com/v1/archive", {
        **_where(latitude, longitude), "daily": ",".join(DAILY),
        "start_date": start.isoformat(), "end_date": end.isoformat(),
    }))


def recent(latitude, longitude, days=14):
    """The last complete days (used to make predictions)."""
    data = _get(FORECAST_URL, {**_where(latitude, longitude), "daily": ",".join(DAILY),
                               "past_days": days, "forecast_days": 1})
    today = data["daily"]["time"][-1]
    frame = _daily_frame(data)
    return frame[frame.index < today]  # today is not finished yet


def live(latitude, longitude):
    """Current conditions plus hourly values for the last and next two days."""
    fields = "temperature_2m,relative_humidity_2m,wind_speed_10m"
    data = _get(FORECAST_URL, {**_where(latitude, longitude), "current": fields + ",apparent_temperature,weather_code,is_day",
                               "hourly": fields, "past_days": 2, "forecast_days": 2})
    hourly = pd.DataFrame(data["hourly"])
    hourly["time"] = pd.to_datetime(hourly["time"])
    return data["current"], hourly.set_index("time"), data.get("timezone")
