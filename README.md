# ML Weather Predictor

Predicts the next day's **average temperature** and **whether it will rain** for any city, using machine learning.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CodeWithHuzaifa-505/ML-Weather-Predictor/blob/main/run_in_colab.ipynb)

## How it works

1. **Data:** 10 years of daily weather from the [Open-Meteo](https://open-meteo.com/) archive (no API key needed).
2. **Features:** temperature, humidity, wind, pressure and rain for the last 3 days, 7-day averages, and the time of year.
3. **Models:** Linear Regression and Random Forest for temperature; Logistic Regression and Random Forest for rain.
4. **Evaluation:** data is split by time. Models are chosen on a validation year and reported on the following test year.
5. **Comparison:** against a "same as today" baseline and the formula from my earlier [rule-based app](https://github.com/CodeWithHuzaifa-505/Weather-Prediction).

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
| `run_in_colab.ipynb` | Runs training in Google Colab |

## Limitations

- The archive is reconstructed (reanalysis) data, not readings from a local weather station.
- The app predicts from recent data of the Open-Meteo forecast API, which can differ slightly from the archive used for training.
- It uses one city's past weather only, so it cannot see approaching weather systems. Professional forecasts are much stronger.
- "Rain" means at least 1 mm in a day. The rain score is not a calibrated probability.

## Author

**Huzaifa Ghouri**, Computer Science, UET Taxila
