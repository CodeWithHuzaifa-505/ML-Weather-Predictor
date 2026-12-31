"""User interface:  streamlit run app.py"""
import pandas as pd
import streamlit as st
from streamlit_js_eval import get_geolocation
from streamlit_searchbox import st_searchbox

import advice
import charts
import data
import effects
import emergency
import model
import sky
import style

st.set_page_config(page_title="ML Weather Predictor", page_icon="🌦️", layout="wide")
appearance = st.session_state.get("dashboard_appearance", "Dark")
st.markdown(style.header(appearance) + effects.CSS + (style.LIGHT_WIDGETS if appearance == "Light" else "") + style.GLASS,
            unsafe_allow_html=True)


# ---------- cached data and models ----------
@st.cache_data(ttl=24 * 3600, show_spinner=False)
def search_cities(text):
    return data.search_cities(text)


def suggest(text):
    if len(text.strip()) < 2:
        return []
    try:
        return search_cities(text.strip())
    except Exception:
        return []


@st.cache_resource(ttl=24 * 3600, max_entries=5, show_spinner="🛰️ Downloading 10 years of data and training models...")
def trained(latitude, longitude):
    return model.train(data.history(latitude, longitude))


@st.cache_data(ttl=3600, show_spinner="Getting recent days...")
def recent(latitude, longitude):
    return data.recent(latitude, longitude)


@st.cache_data(ttl=600, show_spinner="Getting live weather...")
def live(latitude, longitude):
    return data.live(latitude, longitude)


def show(figure):
    charts.apply_appearance(figure, appearance)
    st.plotly_chart(figure, config={"displayModeBar": False, "responsive": True})


def alerts(days):
    """Advice based on the model's forecast for tomorrow."""
    day = days[0]
    found = []
    if day["rain"] >= 0.6:
        found.append(("warning", "☔ Rain is likely tomorrow. Take an umbrella."))
    elif day["rain"] >= 0.35:
        found.append(("info", "🌂 There is some chance of rain tomorrow. An umbrella may help."))
    if day["tmax"] >= 40:
        found.append(("error", "🥵 Very hot day expected. Drink water and avoid the midday sun."))
    elif day["tmax"] >= 35:
        found.append(("warning", "🌞 Hot day expected. Stay hydrated."))
    if day["tmin"] <= 8:
        found.append(("info", "🧥 Cold morning or night expected. Wear warm clothes."))
    if not found:
        found.append(("success", "✅ No rain or temperature alerts for tomorrow."))
    for kind, text in found:
        getattr(st, kind)(text)


# ---------- controls ----------
left, right, palette = st.columns([3, 1.3, 1.3])
with left:
    st.markdown('<div class="at-search-label">🔍 Search city</div>', unsafe_allow_html=True)
    chosen = st_searchbox(suggest, placeholder="Type a city name...", key="city_search", debounce=300,
                          style_overrides=style.search_style(appearance))
unit = right.radio("Unit", ["°C", "°F"], horizontal=True)
palette.radio("Appearance", ["Dark", "Light"], horizontal=True, key="dashboard_appearance")
use_location = st.toggle("📍 Use my location (your browser will ask for permission)")

convert = (lambda c: c * 9 / 5 + 32) if unit == "°F" else (lambda c: c)
scale = 9 / 5 if unit == "°F" else 1

# ---------- load everything ----------
try:
    place, country_code = None, None
    if use_location:
        position = get_geolocation()
        if position and "coords" in position:
            # two decimals is about 1 km, and lets nearby visits share the cache
            latitude = round(position["coords"]["latitude"], 2)
            longitude = round(position["coords"]["longitude"], 2)
            place = "My location"
        else:
            st.info("Waiting for your location. If nothing happens, allow location access or turn this off.")
    if place is None:
        if not chosen:
            st.info("🔍 Type a city name and pick it from the list to see its weather.")
            st.stop()
        found = chosen
        latitude, longitude = found["latitude"], found["longitude"]
        country_code = found.get("country_code")
        place = ", ".join(x for x in (found["name"], found.get("country")) if x)

    bundle = trained(latitude, longitude)
    history = recent(latitude, longitude)
    current, hourly, timezone = live(latitude, longitude)
    country_code = country_code or emergency.country_from_timezone(timezone)
    all_days = model.forecast(bundle, history)
except ValueError as error:
    st.error(str(error))
    st.stop()
except Exception:
    st.error("Could not load weather data. Check your internet connection and try again.")
    st.stop()

now = pd.Timestamp(current["time"])
days = [d for d in all_days if d["date"] > now.normalize()]  # tomorrow onwards
if not days:
    st.error("Recent data is out of date for this location. Please try again later.")
    st.stop()

st.markdown(sky.background(current.get("weather_code"), current.get("is_day", 1)), unsafe_allow_html=True)
st.markdown(style.hero(place, current, days[0], convert, scale, unit), unsafe_allow_html=True)
alerts(days)

advice_tab, forecast_tab, hourly_tab, performance_tab, card_tab = st.tabs(
    ["🧭 Advice", "📅 7-day forecast", "⏱️ Hourly", "🏆 Model performance", "🪪 Model card"])

with advice_tab:
    when = st.radio("Advice for", ["Today (now)", "Tomorrow (ML forecast)"], horizontal=True)
    groups = st.multiselect("Anyone at higher risk? (optional, not saved)", advice.GROUPS)
    if when.startswith("Today"):
        today = [d for d in all_days if d["date"] == now.normalize()]
        high = low = current["apparent_temperature"]
        rain = today[0]["rain"] if today else 0
        humidity, wind = current["relative_humidity_2m"], current["wind_speed_10m"]
        st.caption("Based on how it feels right now and the model's rain chance for today.")
    else:
        high, low, rain = days[0]["tmax"], days[0]["tmin"], days[0]["rain"]
        humidity, wind = history["humidity"].iloc[-1], 0
        st.caption("Based on tomorrow's ML forecast and the latest recorded humidity.")
    tips, warnings = advice.suggestions(high, low, rain, humidity, wind, groups)
    for text in warnings:
        st.warning(text, icon="🚨")
    st.markdown(style.advice_cards(tips), unsafe_allow_html=True)
    st.error(emergency.message(country_code), icon="🚑")
    st.markdown("**Survival cards** (hover or focus on desktop; expanded on mobile)")
    st.markdown(effects.flip_cards(), unsafe_allow_html=True)
    st.caption("General guidance only, not medical advice. If you feel unwell, see a doctor. Sources: "
               "[WHO heat advice](https://www.who.int/news-room/q-a-detail/heatwaves-how-to-stay-cool), "
               "[CDC hypothermia](https://cdc.gov/winter-weather/prevention/index.html).")

with forecast_tab:
    st.markdown(style.cards(days[:7], convert, scale, unit), unsafe_allow_html=True)
    show(charts.outlook(days[:7], convert, scale, unit))

with hourly_tab:
    st.caption("Solid: past hours. Dotted: Open-Meteo's own forecast (not our ML model).")
    window = hourly[(hourly.index >= now - pd.Timedelta(hours=48)) & (hourly.index <= now + pd.Timedelta(hours=24))].copy()
    window["temperature_2m"] = convert(window["temperature_2m"])
    moment = now.floor("h")
    show(charts.hourly(window, "temperature_2m", moment, f"Temperature ({unit})", charts.ORANGE))
    show(charts.hourly(window, "relative_humidity_2m", moment, "Humidity (%)", charts.BLUE))
    show(charts.hourly(window, "wind_speed_10m", moment, "Wind speed (km/h)", charts.YELLOW))

with performance_tab:
    st.caption(f"Measured on unseen data: {bundle['test_period']}. Errors are in °C.")
    target = st.radio("Temperature", ["Max", "Min"], horizontal=True)
    ahead = st.select_slider("Days ahead of the last complete day", options=list(model.HORIZONS), value=2,
                             help="1 is today and 2 is tomorrow.")
    key = "tmax" if target == "Max" else "tmin"
    row = bundle["report"][ahead - 1]
    for column, (label, value) in zip(st.columns(3), row[key]["model"].items()):
        column.metric(label, value)
    first, second, third = st.columns(3)
    first.metric("Rain accuracy", f"{row['rain']['model']['Accuracy (%)']}%")
    second.metric("Condition accuracy", f"{row['sky']['model']}%")
    third.metric("Actual inside range", f"{row[key]['coverage']}%", help="The range aims for 80%.")

    name = f"{key}{ahead}"
    dates = bundle["test_X"].index + pd.Timedelta(days=ahead)
    show(charts.actual_vs_predicted(
        dates, convert(bundle["test_y"][name].values), convert(bundle["test_pred"][name].values),
        bundle["margin"][name] * scale, f"Actual vs predicted {target.lower()} temperature ({unit})"))

    st.markdown("**Compared with simple baselines**")
    st.dataframe(pd.DataFrame({
        "Our model (temperature)": row[key]["model"], "Same as last day": row[key]["baseline"]}).T)
    st.dataframe(pd.DataFrame({
        "Our model (rain)": row["rain"]["model"], "Usual rain rate": row["rain"]["baseline"]}).T)
    st.caption(f"Condition accuracy if we always guess the most common condition: {row['sky']['baseline']}%.")

    show(charts.bars(bundle["importance"], "Feature importance: extra error (°C) when a variable is shuffled"))

with card_tab:
    st.markdown(f"""
### Model card
- **Temperature (min and max):** {bundle['temp_model'].name}, chosen on a validation year
- **Rain probability:** {bundle['rain_model'].name}, chosen on a validation year
- **Weather condition (clear, cloudy, rainy):** Random Forest classifier
- **Data:** Open-Meteo archive (10 years) for training, Open-Meteo forecast API for live data
- **Engineered features:** values of the last 3 days (lags) and 7-day averages of max, min and mean temperature,
  humidity, wind, pressure and rainfall, plus the time of year
- **Range (±):** in 80% of validation cases the error was within this value
- **Limitations:** uses only this location's past weather, so it cannot see approaching weather systems.
  Forecasts several days ahead are weak. Not for safety decisions.
""")

st.caption("Built by Huzaifa Ghouri · Data: Open-Meteo.com")
