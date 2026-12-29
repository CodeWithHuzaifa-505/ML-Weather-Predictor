# ML Weather Predictor

Live weather plus machine learning forecasts of **min/max temperature**, **rain probability** and **weather condition** for the coming 7 days.

**🚀 [Live demo](https://codewithhuzaifa-505-ml-weather-predictor-app-gr3czl.streamlit.app/)**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CodeWithHuzaifa-505/ML-Weather-Predictor/blob/main/run_in_colab.ipynb)

## Features

- Hero card with current weather and tomorrow's ML forecast
- 7-day forecast with an 80% error range (for example, 22°C ± 1.5°C)
- Rain probability, weather condition and practical alerts
- Weather-based advice on clothes, food, drinks, health and safety (rule-based, not medical advice)
- Hourly temperature, humidity and wind charts
- Model evaluation: MAE, RMSE, R², accuracy, actual vs predicted and feature importance
- Animated particles, typing effect, 3D hover and flip cards
- Emergency number that changes with the searched country
- City search, browser location and °C / °F toggle
- Cached API calls and models

## How it works

1. **Data:** 10 years of daily weather from [Open-Meteo](https://open-meteo.com/) (no API key needed).
2. **Features:** lags of the last 3 days and 7-day averages of temperature, humidity, wind, pressure and rain, plus the time of year.
3. **Models:** Ridge Regression or Random Forest for temperature; Logistic Regression or Random Forest for rain; Random Forest for the condition.
4. **Evaluation:** data is split by time. The algorithm and error range come from a validation year, and scores come from the following test year.
5. **Baselines:** results are compared with "same as the last day", the usual rain rate and the most common condition.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py             # web app
python train.py --city Taxila    # print the evaluation
```

## Project structure

| File | Purpose |
|---|---|
| `data.py` | API calls (data layer) |
| `model.py` | Features, training, evaluation and prediction |
| `app.py` | User interface |
| `effects.py` | Particles, typing text and flip cards |
| `emergency.py` | Emergency numbers by country |
| `advice.py` | Weather-based suggestions |
| `charts.py` | Plotly charts |
| `style.py` | Theme and animations |
| `train.py` | Command line evaluation |

## Limitations

- Each forecast uses only one location's past weather, so it cannot see approaching weather systems. Professional forecasts are much stronger, especially several days ahead.
- Training data is reconstructed (reanalysis) data, and live data comes from a different Open-Meteo service.
- Hourly forecast lines come from Open-Meteo, not from these models.

## Author

**Huzaifa Ghouri**, Computer Science, UET Taxila
