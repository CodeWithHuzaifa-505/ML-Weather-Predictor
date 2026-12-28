"""Features, models and evaluation."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RAIN_MM = 1.0  # a day with at least this much rain counts as rainy
BASE = ["temp", "humidity", "wind", "pressure", "rain"]


def make_features(data):
    """Each row uses only information known by the end of that day."""
    data = data.asfreq("D")  # keeps lags correct if a day is missing
    features = {}
    for column in BASE:
        for lag in range(3):
            features[f"{column}_lag{lag}"] = data[column].shift(lag)
        features[f"{column}_avg7"] = data[column].rolling(7).mean()
    angle = 2 * np.pi * data.index.dayofyear / 365.25
    features["season_sin"] = np.sin(angle)
    features["season_cos"] = np.cos(angle)
    return pd.DataFrame(features, index=data.index)


def make_dataset(data):
    X = make_features(data)
    full = data.asfreq("D")
    y = pd.DataFrame({"temp": full["temp"].shift(-1), "rain_mm": full["rain"].shift(-1)})
    keep = X.notna().all(axis=1) & y.notna().all(axis=1)
    y = y[keep]
    y["rain"] = (y.pop("rain_mm") >= RAIN_MM).astype(int)
    return X[keep], y


def temp_models():
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42, n_jobs=-1),
    }


def rain_models():
    return {
        "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")),
        "Random Forest": RandomForestClassifier(n_estimators=200, min_samples_leaf=5, class_weight="balanced", random_state=42, n_jobs=-1),
    }


def temp_scores(real, predicted):
    error = np.abs(np.asarray(real) - np.asarray(predicted))
    return {"MAE (°C)": round(float(mean_absolute_error(real, predicted)), 2),
            "Within 2°C (%)": round(float((error <= 2).mean() * 100), 1)}


def rain_scores(real, predicted):
    return {"Accuracy (%)": round(float(accuracy_score(real, predicted) * 100), 1),
            "F1 (rain)": round(float(f1_score(real, predicted, zero_division=0)), 3)}


def rule_based(data, dates):
    """The formula from my earlier rule-based app (3-day mode), for comparison."""
    full = data.asfreq("D")
    weights = np.array([0.20, 0.30, 0.50])

    def condition_score(code):
        if code >= 95: return 92  # stormy
        if code >= 51: return 75  # rainy
        if code >= 45: return 30  # foggy
        if code == 3: return 40   # cloudy
        if code == 2: return 20   # partly cloudy
        return 5                  # sunny

    temps, rains = [], []
    for date in dates:
        days = full.loc[date - pd.Timedelta(days=2):date]
        t, h, p = days["temp"].values, days["humidity"].values, days["pressure"].values
        trend = lambda v: (v[2] - v[1]) * 0.65 + (v[1] - v[0]) * 0.35
        temps.append(weights @ t + trend(t) * 0.55)
        humidity = min(100, max(5, weights @ h + trend(h) * 0.45))
        score = weights @ [condition_score(c) for c in days["code"]]
        chance = score * 0.55 + max(0, humidity - 40) * 0.65
        change = p[2] - p[0]
        if change <= -6: chance += 25
        elif change <= -3: chance += 12
        elif change >= 4: chance -= 15
        rains.append(int(round(min(98, max(2, chance))) >= 50))
    return np.array(temps), np.array(rains)


def train(data):
    """Choose models on a validation year, then report on a later test year.

    Time order is kept, so the models never learn from the future.
    """
    X, y = make_dataset(data)
    if len(X) < 1095:
        raise ValueError("At least three years of data are needed.")
    fit, valid, test = slice(None, -730), slice(-730, -365), slice(-365, None)
    before_test = slice(None, -365)

    best, report = {}, {}
    for target, models, score, key, sign in [
        ("temp", temp_models, temp_scores, "MAE (°C)", -1),
        ("rain", rain_models, rain_scores, "F1 (rain)", 1),
    ]:
        validation = {}
        for name, model in models().items():
            model.fit(X.iloc[fit], y[target].iloc[fit])
            validation[name] = sign * score(y[target].iloc[valid], model.predict(X.iloc[valid]))[key]
        chosen = max(validation, key=validation.get)

        rows = {}
        for name, model in models().items():
            model.fit(X.iloc[before_test], y[target].iloc[before_test])
            rows[name] = score(y[target].iloc[test], model.predict(X.iloc[test]))
            if name == chosen:
                best[target] = (name, model)
        report[target] = rows

    X_test, y_test = X.iloc[test], y.iloc[test]
    rule_temp, rule_rain = rule_based(data, X_test.index)
    report["temp"]["Rule-based app"] = temp_scores(y_test["temp"], rule_temp)
    report["rain"]["Rule-based app"] = rain_scores(y_test["rain"], rule_rain)
    report["temp"]["Same as today"] = temp_scores(y_test["temp"], X_test["temp_lag0"])
    report["rain"]["Same as today"] = rain_scores(y_test["rain"], (X_test["rain_lag0"] >= RAIN_MM).astype(int))
    report["test_period"] = f"{X_test.index[0]:%Y-%m-%d} to {X_test.index[-1]:%Y-%m-%d}"
    return best, report


def predict_next(best, data):
    row = make_features(data).iloc[[-1]]
    if row.isna().any(axis=None):
        raise ValueError("The last 7 days are incomplete.")
    temp = float(best["temp"][1].predict(row)[0])
    rain_chance = float(best["rain"][1].predict_proba(row)[0, 1])
    rain = bool(best["rain"][1].predict(row)[0])
    return temp, rain, rain_chance
