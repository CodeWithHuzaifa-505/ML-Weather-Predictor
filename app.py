"""Web app:  streamlit run app.py"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import model
import style
import weather

st.set_page_config(page_title="ML Weather Predictor", page_icon="🌦️")
st.markdown(style.header(), unsafe_allow_html=True)


@st.cache_resource(ttl=24 * 3600, show_spinner="🛰️ Downloading data and training models...")
def load(city):
    place = weather.find_city(city)
    best, report = model.train(weather.history(place))
    return place, best, report


@st.cache_data(ttl=3600, show_spinner="Getting the latest weather...")
def latest(latitude, longitude):
    return weather.recent({"latitude": latitude, "longitude": longitude})


def finish(figure, title):
    figure.update_layout(title=title, height=340, margin=dict(l=10, r=10, t=50, b=10),
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(figure, config={"displayModeBar": False})


def trend_chart(data, day, temp):
    """Recent temperatures, then an animated dashed line to the prediction."""
    last = data.index[-1]
    figure = go.Figure([
        go.Scatter(x=data.index, y=data["temp"], name="Recorded", mode="lines+markers",
                   line=dict(color="#38bdf8", width=4, shape="spline"),
                   fill="tozeroy", fillcolor="rgba(56,189,248,.12)"),
        go.Scatter(x=[last, day], y=[data["temp"].iloc[-1], temp], name="Predicted", mode="lines+markers",
                   line=dict(color="#f59e0b", width=4, dash="dot"), marker=dict(size=[0, 14])),
    ])
    low = min(data["temp"].min(), temp) - 4
    high = max(data["temp"].max(), temp) + 4
    figure.update_yaxes(range=[low, high], title="°C")
    finish(figure, "Temperature trend")


def compare_chart(rows, column, title, used):
    scores = pd.DataFrame(rows).T[column]
    figure = go.Figure(go.Bar(
        x=scores.values, y=scores.index, orientation="h", text=scores.values, textposition="auto",
        marker_color=["#f59e0b" if name == used else "#38bdf8" for name in scores.index]))
    figure.update_yaxes(autorange="reversed")
    finish(figure, title)


city = st.text_input("🔍 Search any city", "Taxila")

if city.strip():
    try:
        place, best, report = load(city.strip())
        data = latest(place["latitude"], place["longitude"])
        temp, rain, chance = model.predict_next(best, data)
    except ValueError as error:
        st.error(str(error))
    except Exception:
        st.error("Could not load weather data. Check your internet connection and try again.")
    else:
        day = data.index[-1] + pd.Timedelta(days=1)
        today = data.iloc[-1]
        st.markdown(style.hero(place, day, temp, rain, chance), unsafe_allow_html=True)

        forecast, performance, about = st.tabs(["📈 Trend", "🏆 Model performance", "💡 How it works"])

        with forecast:
            st.markdown(f"**Latest recorded day: {data.index[-1]:%d %B}**")
            st.markdown(style.cards([
                ("🌡️ Temperature", f"{today['temp']:.1f}°C"),
                ("💧 Humidity", f"{today['humidity']:.0f}%"),
                ("💨 Max wind", f"{today['wind']:.0f} km/h"),
                ("🧭 Pressure", f"{today['pressure']:.0f} hPa"),
                ("☔ Rain", f"{today['rain']:.1f} mm"),
            ]), unsafe_allow_html=True)
            trend_chart(data, day, temp)

        with performance:
            st.write(f"Tested on unseen data from {report['test_period']}. Orange is the model in use.")
            compare_chart(report["temp"], "MAE (°C)", "Temperature error in °C (lower is better)", best["temp"][0])
            compare_chart(report["rain"], "F1 (rain)", "Rain F1 score (higher is better)", best["rain"][0])
            with st.expander("See all numbers"):
                st.dataframe(pd.DataFrame(report["temp"]).T)
                st.dataframe(pd.DataFrame(report["rain"]).T)

        with about:
            st.markdown("""
1. **Data:** 10 years of daily weather from Open-Meteo.
2. **Features:** the last 3 days, 7-day averages and the time of year.
3. **Models:** Linear Regression, Logistic Regression and Random Forest.
4. **Testing:** split by time, so models never learn from the future.

This is a learning project. For official warnings, check your national weather service.
""")

st.caption("Built by Huzaifa Ghouri · Data: Open-Meteo.com")
