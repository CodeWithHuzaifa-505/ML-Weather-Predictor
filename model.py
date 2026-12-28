"""Feature engineering, training, evaluation and prediction."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Horizon 1 is the day after the last complete day (today, in the live app).
HORIZONS = range(1, 9)
RAIN_MM = 1.0
CONDITIONS = ["Clear", "Cloudy", "Rainy"]
VARIABLES = {"tmax": "Max temperature", "tmin": "Min temperature", "temp": "Mean temperature",
             "humidity": "Humidity", "wind": "Wind", "pressure": "Pressure", "rain": "Rainfall"}
YEAR = 365
GAP = max(HORIZONS)  # rows dropped between splits so targets never overlap the next split


def make_features(data):
    """Lag features: each row uses only what was known by the end of that day."""
    data = data.asfreq("D")
    features = {}
    for column in VARIABLES:
        for lag in range(3):
            features[f"{column}_lag{lag}"] = data[column].shift(lag)
        features[f"{column}_avg7"] = data[column].rolling(7).mean()
    angle = 2 * np.pi * data.index.dayofyear / 365.25
    features["season_sin"] = np.sin(angle)
    features["season_cos"] = np.cos(angle)
    return pd.DataFrame(features, index=data.index)


def condition_class(code):
    """WMO weather code to 0 = clear, 1 = cloudy or fog, 2 = rain, snow or storm."""
    return np.select([code >= 51, code >= 2], [2, 1], 0)


def make_dataset(data):
    X = make_features(data)
    full = data.asfreq("D")
    targets = {}
    for h in HORIZONS:
        for column in ("tmin", "tmax", "rain", "code"):
            targets[f"{column}{h}"] = full[column].shift(-h)
    y = pd.DataFrame(targets)
    keep = X.notna().all(axis=1) & y.notna().all(axis=1)
    return X[keep], y[keep]


TEMP_COLUMNS = [f"{name}{h}" for h in HORIZONS for name in ("tmin", "tmax")]
RAIN_COLUMNS = [f"rain{h}" for h in HORIZONS]
CODE_COLUMNS = [f"code{h}" for h in HORIZONS]


class TempModel:
    def __init__(self, kind):
        self.name = kind
        self.model = (make_pipeline(StandardScaler(), Ridge(alpha=1.0)) if kind == "Ridge Regression"
                      else RandomForestRegressor(n_estimators=100, min_samples_leaf=5, max_features=0.5,
                                                 random_state=42, n_jobs=-1))

    def fit(self, X, y):
        self.model.fit(X, y[TEMP_COLUMNS])
        return self

    def predict(self, X):
        return pd.DataFrame(self.model.predict(X), index=X.index, columns=TEMP_COLUMNS)


class RainModel:
    """Probability of rain for every horizon."""

    def __init__(self, kind):
        self.name = kind

    def fit(self, X, y):
        wet = (y[RAIN_COLUMNS] >= RAIN_MM).astype(int)
        if self.name == "Logistic Regression":
            self.models = [make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X, wet[c])
                           for c in RAIN_COLUMNS]
        else:
            self.forest = RandomForestClassifier(n_estimators=100, min_samples_leaf=10,
                                                 random_state=42, n_jobs=-1).fit(X, wet)
        return self

    def predict(self, X):
        if self.name == "Logistic Regression":
            chances = [m.predict_proba(X)[:, list(m.classes_).index(1)] if 1 in m.classes_ else np.zeros(len(X))
                       for m in self.models]
        else:
            chances = [p[:, list(c).index(1)] if 1 in c else np.zeros(len(X))
                       for p, c in zip(self.forest.predict_proba(X), self.forest.classes_)]
        return pd.DataFrame(np.column_stack(chances), index=X.index, columns=RAIN_COLUMNS)


def regression_scores(real, predicted):
    return {"MAE (°C)": round(float(mean_absolute_error(real, predicted)), 2),
            "RMSE (°C)": round(float(np.sqrt(mean_squared_error(real, predicted))), 2),
            "R²": round(float(r2_score(real, predicted)), 3)}


def rain_scores(real, chance):
    wet = (chance >= 0.5).astype(int)
    return {"Accuracy (%)": round(float(accuracy_score(real, wet) * 100), 1),
            "F1": round(float(f1_score(real, wet, zero_division=0)), 3),
            "Brier": round(float(np.mean((chance - real) ** 2)), 3)}


def train(data):
    """Split by time: fit, then a validation year (model choice and intervals), then a test year."""
    X, y = make_dataset(data)
    if len(X) < 3 * YEAR:
        raise ValueError("Not enough weather history for this location.")
    fit = slice(None, -2 * YEAR - GAP)
    valid = slice(-2 * YEAR, -YEAR - GAP)
    before_test = slice(None, -YEAR - GAP)
    test = slice(-YEAR, None)

    # choose each algorithm on the validation year
    temp_errors, temp_valid = {}, {}
    for kind in ("Ridge Regression", "Random Forest"):
        predicted = TempModel(kind).fit(X.iloc[fit], y.iloc[fit]).predict(X.iloc[valid])
        temp_valid[kind] = predicted
        temp_errors[kind] = (predicted - y.iloc[valid][TEMP_COLUMNS]).abs().mean().mean()
    temp_kind = min(temp_errors, key=temp_errors.get)

    wet_valid = (y.iloc[valid][RAIN_COLUMNS] >= RAIN_MM).astype(int)
    rain_errors = {}
    for kind in ("Logistic Regression", "Random Forest"):
        chance = RainModel(kind).fit(X.iloc[fit], y.iloc[fit]).predict(X.iloc[valid])
        rain_errors[kind] = ((chance - wet_valid) ** 2).mean().mean()
    rain_kind = min(rain_errors, key=rain_errors.get)

    # 80% interval half-width: how far off the chosen model was on validation data
    margin = (temp_valid[temp_kind] - y.iloc[valid][TEMP_COLUMNS]).abs().quantile(0.8)

    X_fit, y_fit, X_test, y_test = X.iloc[before_test], y.iloc[before_test], X.iloc[test], y.iloc[test]
    temp_model = TempModel(temp_kind).fit(X_fit, y_fit)
    rain_model = RainModel(rain_kind).fit(X_fit, y_fit)
    classes = pd.DataFrame(condition_class(y_fit[CODE_COLUMNS].values), index=X_fit.index, columns=CODE_COLUMNS)
    sky_model = RandomForestClassifier(n_estimators=100, min_samples_leaf=10,
                                       random_state=42, n_jobs=-1).fit(X_fit, classes)

    temp_test = temp_model.predict(X_test)
    rain_test = rain_model.predict(X_test)
    sky_test = sky_model.predict(X_test)

    report = []
    for h in HORIZONS:
        row = {"horizon": h}
        for name in ("tmin", "tmax"):
            column = f"{name}{h}"
            row[name] = {
                "model": regression_scores(y_test[column], temp_test[column]),
                "baseline": regression_scores(y_test[column], X_test[f"{name}_lag0"]),
                "coverage": round(float(((temp_test[column] - y_test[column]).abs() <= margin[column]).mean() * 100), 1),
            }
        wet = (y_test[f"rain{h}"] >= RAIN_MM).astype(int)
        usual = float((y_fit[f"rain{h}"] >= RAIN_MM).mean())
        row["rain"] = {"model": rain_scores(wet, rain_test[f"rain{h}"]),
                       "baseline": rain_scores(wet, pd.Series(usual, index=wet.index))}
        real_sky = condition_class(y_test[f"code{h}"].values)
        common = np.bincount(classes[f"code{h}"], minlength=3).argmax()
        row["sky"] = {"model": round(float(accuracy_score(real_sky, sky_test[:, h - 1]) * 100), 1),
                      "baseline": round(float((real_sky == common).mean() * 100), 1)}
        report.append(row)

    return {
        "temp_model": temp_model, "rain_model": rain_model, "sky_model": sky_model,
        "margin": margin, "report": report,
        "importance": importance(temp_model, X_test, y_test),
        "test_X": X_test, "test_y": y_test, "test_pred": temp_test,
        "test_period": f"{X_test.index[0]:%d %b %Y} to {X_test.index[-1]:%d %b %Y}",
    }


def importance(temp_model, X, y):
    """Permutation importance: extra error on tomorrow's max when one variable is shuffled."""
    error = lambda frame: (temp_model.predict(frame)["tmax2"] - y["tmax2"]).abs().mean()
    base = error(X)
    rng = np.random.default_rng(42)
    groups = {**VARIABLES, "season": "Time of year"}
    result = {}
    for prefix, label in groups.items():
        columns = [c for c in X.columns if c.startswith(prefix + "_")]
        shuffled = X.copy()
        shuffled[columns] = X[columns].values[rng.permutation(len(X))]
        result[label] = float(error(shuffled) - base)
    return pd.Series(result).sort_values()


def forecast(bundle, recent):
    """One row per day, starting with the day after the last complete day."""
    row = make_features(recent).iloc[[-1]]
    if row.isna().any(axis=None):
        raise ValueError("The last 7 days of data are incomplete for this location.")
    temps = bundle["temp_model"].predict(row).iloc[0]
    rain = bundle["rain_model"].predict(row).iloc[0]
    sky = bundle["sky_model"].predict(row)[0]
    days = []
    for h in HORIZONS:
        low, high = sorted((temps[f"tmin{h}"], temps[f"tmax{h}"]))
        days.append({"date": row.index[0] + pd.Timedelta(days=h), "tmin": low, "tmax": high,
                     "tmin_margin": bundle["margin"][f"tmin{h}"], "tmax_margin": bundle["margin"][f"tmax{h}"],
                     "rain": float(rain[f"rain{h}"]), "sky": CONDITIONS[int(sky[h - 1])]})
    return days
