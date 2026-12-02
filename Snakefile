from pathlib import Path

RAW = sorted(str(path) for path in Path("data/raw").glob("*.csv"))
if len(RAW) != 12:
    raise ValueError("Place the 12 station CSVs directly in data/raw/.")

PREPARED = "data/processed/air_quality_prepared.csv"
FIGURES = "results/figures/"


rule all:
    input:
        FIGURES + "seasonal_pm25_boxplot.png",
        FIGURES + "weather_pearson_heatmap.png",
        FIGURES + "pm25_actual_vs_predicted.png",
        FIGURES + "pm25_residuals.png",


rule prepare:
    input:
        RAW,
        "src/data_loader.py",
        "src/data_preparation.py",
    output:
        PREPARED
    shell:
        "python -c 'from src.data_loader import load_data; "
        "from src.data_preparation import prepare_data; "
        'prepare_data(load_data("data/raw"), "data/processed")\''


rule statistics:
    input:
        PREPARED,
        "src/statistical_analysis.py",
    output:
        FIGURES + "seasonal_pm25_boxplot.png",
        FIGURES + "weather_pearson_heatmap.png",
    shell:
        "MPLBACKEND=Agg python src/statistical_analysis.py"


rule regression:
    input:
        PREPARED,
        "src/regression_analysis.py",
    output:
        FIGURES + "pm25_actual_vs_predicted.png",
        FIGURES + "pm25_residuals.png",
    shell:
        "MPLBACKEND=Agg python src/regression_analysis.py"
