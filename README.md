# ML Weather Predictor

Predicts the next day's **average temperature** and **whether it will rain** for any city, using machine learning.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CodeWithHuzaifa-505/ML-Weather-Predictor/blob/main/run_in_colab.ipynb)

**🚀 [Live demo](https://codewithhuzaifa-505-ml-weather-predictor-app-gr3czl.streamlit.app/)**

## How it works

1. **Data:** 10 years of daily weather from the [Open-Meteo](https://open-meteo.com/) archive (no API key needed).
2. **Features:** temperature, humidity, wind, pressure and rain for the last 3 days, 7-day averages, and the time of year.
3. **Models:** Linear Regression and Random Forest for temperature; Logistic Regression and Random Forest for rain.
4. **Evaluation:** data is split by time. Models are chosen on a validation year and reported on the following test year.
5. **Comparison:** against a "same as today" baseline and the formula from my earlier [rule-based app](https://github.com/CodeWithHuzaifa-505/Weather-Prediction).

## Results: Taxila

Test period: 21 December 2025 to 20 December 2026, after training on earlier years.

| Next-day temperature | MAE (°C) | Within 2°C |
|---|---|---|
| **Linear Regression** (used) | **0.91** | **91.8%** |
| Random Forest | 0.94 | 90.1% |
| Same as today | 1.01 | 88.8% |
| Rule-based app | 1.03 | 88.8% |

| Next-day rain | Accuracy | F1 (rain) |
|---|---|---|
| Logistic Regression | 72.6% | 0.569 |
| **Random Forest** (used) | **74.8%** | **0.566** |
| Same as today | 73.2% | 0.524 |
| Rule-based app | 72.1% | 0.553 |

**What this shows**

- Linear Regression lowers the temperature error by about 10% compared with "same as today".
- The rule-based formula did not beat that simple baseline on temperature.
- Rain is much harder: the models are only slightly better than the baselines.

## Run it

```bash
pip install -r requirements.txt
python train.py --city Taxila    # train and print the results
streamlit run app.py             # open the web app
```

## Project structure

| File | Purpose |
|---|---|
| `weather.py` | Downloads data |
| `model.py` | Features, models and evaluation |
| `train.py` | Command line training |
| `app.py` | Streamlit web app |
| `style.py` | Design and animations |
| `run_in_colab.ipynb` | Runs training in Google Colab |

## Limitations

- The archive is reconstructed (reanalysis) data, not readings from a local weather station.
- The app predicts from recent data of the Open-Meteo forecast API, which can differ slightly from the archive used for training.
- It uses one city's past weather only, so it cannot see approaching weather systems. Professional forecasts are much stronger.
- "Rain" means at least 1 mm in a day. The rain score is not a calibrated probability.

## Author

**Huzaifa Ghouri**, Computer Science, UET Taxila
