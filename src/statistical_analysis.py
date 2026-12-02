from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
TARGET = "PM2.5"
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
WEATHER = ["TEMP", "DEWP", "PRES", "WSPM", "RAIN"]


def seasonal_summary(data):
    """
    Calculate the count and summary statistics for each season.
    """
    rows = []
    for season in SEASONS:
        readings = data.loc[data["season"] == season, TARGET].dropna()
        rows.append({
            "season": season,
            "count": readings.count(),
            "mean": readings.mean(),
            "median": readings.median(),
            "std": readings.std(),
            "min": readings.min(),
            "max": readings.max(),
        })
    return pd.DataFrame(rows).set_index("season")


def weekly_pm25(data):
    """
    Return PM2.5 averages for complete weeks within a single season.
    """
    observations = data.copy()
    observations["date"] = data["datetime"].dt.normalize()
    station_days = observations.groupby(
        ["date", "station", "season"], as_index=False
    )[TARGET].mean()
    days = station_days.groupby(["date", "season"], as_index=False)[TARGET].mean()
    calendar = days.set_index("date")
    weeks = calendar.resample("W-SUN").agg(
        pm25=(TARGET, "mean"),
        day_count=(TARGET, "count"),
        season_count=("season", "nunique"),
        season=("season", "first"),
    )
    complete = weeks["day_count"] == 7
    single_season = weeks["season_count"] == 1
    return weeks.loc[complete & single_season]


def holm_adjust(p_values):
    """
    Adjust p-values for multiple comparisons and keep their original order.
    """
    p_values = list(p_values)
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted = np.empty(len(p_values))
    previous = 0.0
    for rank, index in enumerate(order):
        corrected = p_values[index] * (len(p_values) - rank)
        previous = min(1.0, max(previous, corrected))
        adjusted[index] = previous
    return adjusted


def seasonal_tests(weeks, alpha=0.05):
    """
    Compare four seasons and test pairs when the overall result is significant.
    """
    groups = [weeks.loc[weeks["season"].eq(season), "pm25"] for season in SEASONS]
    if any(len(group) < 5 for group in groups):
        raise ValueError("Need at least five complete weeks per season.")
    omnibus = stats.kruskal(*groups)
    pairs = []
    if omnibus.pvalue < alpha:
        for (name_a, group_a), (name_b, group_b) in combinations(zip(SEASONS, groups), 2):
            test = stats.mannwhitneyu(group_a, group_b, alternative="two-sided")
            pairs.append((name_a, name_b, test.statistic, test.pvalue))
    posthoc = pd.DataFrame(pairs, columns=["season_a", "season_b", "U", "p"])
    posthoc["p_holm"] = holm_adjust(posthoc["p"])
    return omnibus, posthoc


def weather_correlations(data):
    """
    Return Pearson and Spearman results for valid PM2.5 and weather pairs.
    """
    rows = []
    for variable in WEATHER:
        pairs = data[[TARGET, variable]].dropna()
        row = {
            "variable": variable,
            "n": len(pairs),
            "pearson_r": np.nan,
            "pearson_p": np.nan,
            "spearman_rho": np.nan,
            "spearman_p": np.nan,
        }
        if len(pairs) >= 3 and pairs.nunique().min() >= 2:
            pm25 = pairs[TARGET]
            weather = pairs[variable]
            pearson_r, pearson_p = stats.pearsonr(pm25, weather)
            spearman_r, spearman_p = stats.spearmanr(pm25, weather)
            row["pearson_r"] = pearson_r
            row["pearson_p"] = pearson_p
            row["spearman_rho"] = spearman_r
            row["spearman_p"] = spearman_p
        rows.append(row)
    return pd.DataFrame(rows).set_index("variable")


def seasonal_boxplot(data, path):
    """
    Save a boxplot of hourly PM2.5 measurements for each season.
    """
    groups = [data.loc[data["season"].eq(season), TARGET].dropna() for season in SEASONS]
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.boxplot(groups, showfliers=False, patch_artist=True,
               boxprops={"facecolor": "#a9dfcf"}, medianprops={"color": "#173d38"})
    ax.set_xticks(range(1, len(SEASONS) + 1), SEASONS)
    ax.set(title="Hourly PM2.5 by season", ylabel="PM2.5 (µg/m³)")
    ax.grid(axis="y", alpha=0.25)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def correlation_heatmap(matrix, path):
    """
    Save the Pearson correlation matrix as a heatmap.
    """
    import seaborn as sns

    fig, ax = plt.subplots(figsize=(7, 5.5), layout="constrained")
    sns.heatmap(matrix, vmin=-1, vmax=1, center=0, cmap="vlag",
                annot=True, fmt=".2f", square=True, ax=ax)
    ax.set_title("Pearson correlations · pairwise complete observations")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    """
    Run the seasonal and weather analyses and save both figures.
    """
    data = pd.read_csv(ROOT / "data/processed/air_quality_prepared.csv",
                       parse_dates=["datetime"])
    figures = ROOT / "results/figures"
    figures.mkdir(parents=True, exist_ok=True)
    print("H1: Seasonal summary (hourly station observations)")
    print(seasonal_summary(data).round(2).to_string())
    weeks = weekly_pm25(data)
    print("\nComplete weeks per season")
    print(weeks.groupby("season")["pm25"].agg(["count", "median"]).round(2).to_string())
    omnibus, posthoc = seasonal_tests(weeks)
    print(f"\nKruskal–Wallis H={omnibus.statistic:.4f}, p={omnibus.pvalue:.4g}")
    if not posthoc.empty:
        print(posthoc.to_string(index=False, float_format=lambda x: f"{x:.5g}"))
    seasonal_boxplot(data, figures / "seasonal_pm25_boxplot.png")
    print("\nH2: Weather correlations (nominal p-values)")
    print(weather_correlations(data).to_string(float_format=lambda x: f"{x:.6g}"))
    matrix = data[[TARGET, *WEATHER]].corr(method="pearson")
    correlation_heatmap(matrix, figures / "weather_pearson_heatmap.png")


if __name__ == "__main__":
    main()

