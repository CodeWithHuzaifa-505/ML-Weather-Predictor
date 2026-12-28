"""Web app:  streamlit run app.py"""
import pandas as pd
import streamlit as st

import model
import weather

st.set_page_config(page_title="ML Weather Predictor", page_icon="🌦️")
st.title("🌦️ ML Weather Predictor")
st.caption("Next-day temperature and rain, predicted by models trained on 10 years of weather data.")


@st.cache_resource(ttl=24 * 3600, show_spinner="Downloading data and training models...")
def load(city):
    place = weather.find_city(city)
    best, report = model.train(weather.history(place))
    return place, best, report


city = st.text_input("City", "Taxila")

if city.strip():
    try:
        place, best, report = load(city.strip())
        data = weather.recent(place)
        temp, rain, chance = model.predict_next(best, data)
    except ValueError as error:
        st.error(str(error))
    except Exception:
        st.error("Could not load weather data. Check your internet connection and try again.")
    else:
        day = data.index[-1] + pd.Timedelta(days=1)
        st.subheader(f"{place['name']}, {place.get('country', '')}: {day:%A, %d %B %Y}")
        left, right = st.columns(2)
        left.metric("Average temperature", f"{temp:.1f} °C")
        right.metric("Rain", "Likely" if rain else "Unlikely", f"score {chance:.0%}", delta_color="off")

        st.line_chart(data["temp"].rename("Temperature (°C)"))

        st.header("How good is it?")
        st.write(f"Tested on unseen data from {report['test_period']}.")
        st.write("**Temperature**")
        st.dataframe(pd.DataFrame(report["temp"]).T)
        st.write("**Rain**")
        st.dataframe(pd.DataFrame(report["rain"]).T)
        st.caption(f"Models in use: {best['temp'][0]} (temperature), {best['rain'][0]} (rain). "
                   "Data: Open-Meteo.com. For official warnings, check your national weather service.")
