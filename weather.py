"""Download daily weather from Open-Meteo (free, no API key)."""
import datetime as dt

import pandas as pd
import requests

COLUMNS = {
    "temperature_2m_mean": "temp",
    "relative_humidity_2m_mean": "humidity",
    "wind_speed_10m_max": "wind",
    "pressure_msl_mean": "pressure",
    "precipitation_sum": "rain",
    "weather_code": "code",
}


def _get(url, params):
    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    return response.json()


def find_city(name):
    data = _get("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 1})
    if not data.get("results"):
        raise ValueError(f"City not found: {name}")
    return data["results"][0]


def _to_frame(data):
    daily = data["daily"]
    frame = pd.DataFrame(daily).rename(columns=COLUMNS)
    frame["date"] = pd.to_datetime(frame.pop("time"))
    return frame.set_index("date").astype(float).dropna()


def history(place, years=10):
    """Past weather from the Open-Meteo archive."""
    end = dt.date.today() - dt.timedelta(days=7)  # the archive lags by a few days
    start = end - dt.timedelta(days=365 * years)
    return _to_frame(_get("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": place["latitude"], "longitude": place["longitude"],
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "daily": ",".join(COLUMNS), "timezone": "auto",
    }))


def recent(place, days=14):
    """The last few complete days, used to predict the next day."""
    data = _get("https://api.open-meteo.com/v1/forecast", {
        "latitude": place["latitude"], "longitude": place["longitude"],
        "past_days": days, "forecast_days": 1,
        "daily": ",".join(COLUMNS), "timezone": "auto",
    })
    today = data["daily"]["time"][-1]
    frame = _to_frame(data)
    return frame[frame.index < today]  # today is not finished yet
