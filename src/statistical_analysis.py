from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TARGET = "PM2.5"
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]


def seasonal_summary(data):
    """Summarize hourly PM2.5 readings for each season."""
    return (
        data.groupby("season")[TARGET]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .reindex(SEASONS)
    )


def main():
    csv_path = ROOT / "data" / "processed" / "air_quality_prepared.csv"
    data = pd.read_csv(csv_path)
    summary = seasonal_summary(data)
    print("H1 — Hourly PM2.5 by season")
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
