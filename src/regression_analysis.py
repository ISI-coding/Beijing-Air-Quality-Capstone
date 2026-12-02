from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WEATHER = ["TEMP", "DEWP", "PRES", "WSPM", "RAIN"]
TARGET = "PM2.5"


def chronological_split(data, train_fraction=0.80):
    """
    Split earlier and later timestamps without separating stations at one hour.
    """
    data = data.sort_values("datetime")
    times = data["datetime"].drop_duplicates().reset_index(drop=True)
    split_index = int(len(times) * train_fraction)
    if not 0 < train_fraction < 1 or not 0 < split_index < len(times):
        raise ValueError("The split must have at least one timestamp on each side.")
    boundary = times.iloc[split_index]
    earlier = data["datetime"] < boundary
    return data.loc[earlier], data.loc[~earlier]


def fit_weather_medians(train):
    """
    Calculate weather medians from training observations only.
    """
    medians = train[WEATHER].median()
    if medians.isna().any():
        missing = ", ".join(medians.index[medians.isna()])
        raise ValueError(f"No training values for: {missing}")
    return medians


def design_matrix(data, weather_medians):
    """
    Build the intercept, weather and cyclic time columns for linear regression.
    """
    columns = [np.ones(len(data))]
    for name in WEATHER:
        values = data[name].fillna(weather_medians[name])
        columns.append(values.to_numpy(dtype=float))

    hour = data["datetime"].dt.hour.to_numpy()
    month = data["datetime"].dt.month.to_numpy()
    hour_angle = 2 * np.pi * hour / 24
    month_angle = 2 * np.pi * (month - 1) / 12

    columns.append(np.sin(hour_angle))
    columns.append(np.cos(hour_angle))
    columns.append(np.sin(month_angle))
    columns.append(np.cos(month_angle))
    return np.column_stack(columns)


def evaluate(actual, predicted):
    """
    Calculate test R², MAE and RMSE from actual and predicted PM2.5.
    """
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if actual.ndim != 1 or actual.shape != predicted.shape or actual.size == 0:
        raise ValueError("Expected two nonempty 1D arrays of the same length.")

    errors = actual - predicted
    squared_errors = errors ** 2
    mse = np.mean(squared_errors)
    rmse = np.sqrt(mse)
    mae = np.mean(np.abs(errors))

    differences_from_mean = actual - actual.mean()
    total_variation = np.sum(differences_from_mean ** 2)
    r2 = np.nan
    if total_variation > 0:
        r2 = 1 - squared_errors.sum() / total_variation

    return {"R2": r2, "MAE": mae, "RMSE": rmse}


def prediction_plots(actual, predicted, figures):
    """
    Save the actual-versus-predicted and residual plots for the holdout.
    """
    rng = np.random.default_rng(42)
    sample = rng.choice(len(actual), min(6000, len(actual)), replace=False)
    actual, predicted = actual[sample], predicted[sample]
    low = min(actual.min(), predicted.min())
    high = max(actual.max(), predicted.max())

    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    ax.scatter(actual, predicted, s=8, alpha=0.18, color="#117e77")
    ax.plot([low, high], [low, high], "--", color="#9e4e29")
    ax.set(title="Actual versus predicted PM2.5",
           xlabel="Actual (µg/m³)", ylabel="Predicted (µg/m³)")
    fig.savefig(figures / "pm25_actual_vs_predicted.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    ax.scatter(predicted, actual - predicted, s=8, alpha=0.18, color="#117e77")
    ax.axhline(0, linestyle="--", color="#9e4e29")
    ax.set(title="Regression residuals",
           xlabel="Predicted PM2.5 (µg/m³)", ylabel="Actual − predicted (µg/m³)")
    fig.savefig(figures / "pm25_residuals.png", dpi=150)
    plt.close(fig)


def main():
    """
    Fit the baseline and linear models and score them on later timestamps.
    """
    csv_path = ROOT / "data/processed/air_quality_prepared.csv"
    data = pd.read_csv(csv_path, parse_dates=["datetime"])
    data = data.dropna(subset=["datetime", TARGET])
    train, test = chronological_split(data)

    weather_medians = fit_weather_medians(train)
    x_train = design_matrix(train, weather_medians)
    x_test = design_matrix(test, weather_medians)
    y_train = train[TARGET].to_numpy()
    y_test = test[TARGET].to_numpy()

    baseline_predictions = np.full(len(y_test), y_train.mean())
    coefficients, _, _, _ = np.linalg.lstsq(x_train, y_train, rcond=None)
    linear_predictions = x_test @ coefficients

    rows = []
    for name, predictions in [
        ("Training mean", baseline_predictions),
        ("Linear regression", linear_predictions),
    ]:
        scores = evaluate(y_test, predictions)
        rows.append({"Model": name, **scores})

    print(f"Train: {len(train):,} rows through {train['datetime'].max()}")
    print(f"Test:  {len(test):,} rows from {test['datetime'].min()}")
    print(pd.DataFrame(rows).set_index("Model").round(5).to_string())
    print(f"Negative linear predictions: {(linear_predictions < 0).sum():,}")

    figures = ROOT / "results/figures"
    figures.mkdir(parents=True, exist_ok=True)
    prediction_plots(y_test, linear_predictions, figures)


if __name__ == "__main__":
    main()
