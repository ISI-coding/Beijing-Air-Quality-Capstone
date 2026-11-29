from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import load_data
from data_preparation import prepare_data

def inspect_data(df):
    """
    Displays basic information and statistics about the dataset.
    
    Parameters:
    df: pd.DataFrame
    Combined dataset containing measurements from all monitoring stations.
    
    Returns: None
    Prints dataset information and statistics to the terminal.
    """
    print("\nDATASET OVERVIEW")
    print("----------------")
    print("Number of rows:", df.shape[0])
    print("Number of columns:", df.shape[1])

    print("\nOBSERVATIONS PER STATION")
    print("------------------------")
    print(df["station"].value_counts().sort_index())

    print("\nDATASET TIME PERIOD")
    print("-------------------")
    print("First year:", df["year"].min())
    print("Last year:", df["year"].max())

    print("\nMISSING VALUES (%)")
    print("------------------")
    missing_percentage = df.isnull().mean() * 100
    print("Missing percentage:")
    print(missing_percentage.round(2).astype(str) + "%") 

    print("\nPM2.5 STATISTICS")
    print("----------------")
    print(df["PM2.5"].describe().round(2))

def plot_pm25_histogram(df, output_dir):
    """
    Create and save a histogram showing the distribution of 
    PM2.5 concentrations.
    
    Parameters
    df: pd.DataFrame
    Combined air quality dataset.
    output_dir: str or Path
    Directory where the histogram will be saved.
    
    Returns: None
    """
    pm25 = df["PM2.5"].dropna()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 6))
    plt.hist(pm25, bins=50, edgecolor="black")
    plt.title("Distribution of PM2.5 Concentrations")
    plt.xlabel("PM2.5 concentration (micrograms per cubic metre)")
    plt.ylabel("Number of observations")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    output_file = output_dir / "pm25_histogram.png"
    plt.savefig(output_file, dpi=300)
    plt.show()

    print("\nHistogram saved to:", output_file)
    print("")
def plot_pm25_boxplot(df, output_dir):
    """
    Create and save a boxplot of PM2.5 concentrations.
    """
    pm25 = df["PM2.5"].dropna()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 6))
    plt.boxplot(pm25)
    plt.xticks([1], ["All observations"])
    plt.title("Boxplot of PM2.5 Concentrations")
    plt.ylabel("PM2.5 concentraition (micrograms per cubic metre)")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    output_file = output_dir / "pm25_boxplot.png"
    plt.savefig(output_file, dpi=300)
    plt.show()

    print("\nBoxplot saved to:", output_file)
    print("")
def plot_monthly_pm25(df, output_dir):
    """
    Create and save a line graph showing monthly average PM2.5
    concentrations over the dataset period.
    """
    monthly_avg = df.groupby(["year", "month"], as_index=False)["PM2.5"].mean()
    monthly_avg["date"] = pd.to_datetime(monthly_avg[["year", "month"]].assign(day=1))

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 6))
    plt.plot(monthly_avg["date"], monthly_avg["PM2.5"], marker="o")
    plt.title("Monthly Average PM2.5 Concentration")
    plt.xlabel("Month")
    plt.ylabel("Average PM2.5 concentration (micrograms per cubic metre)")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.gcf().autofmt_xdate()

    output_file = output_dir / "pm25_monthly_average.png"
    plt.savefig(output_file, dpi=300)
    plt.show()

    print("\nMonthly graph saved to:", output_file)
    print("")
def plot_station_pm25(df, output_dir):
    """
    Create and save a bar chart comparing average PM2.5
    concentrations across monitoring stations.
    """
    station_avg = df.groupby("station")["PM2.5"].mean()
    station_avg = station_avg.sort_values()

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 6))
    plt.bar(station_avg.index, station_avg.values)
    plt.title("Average PM2.5 Concentration by Monitoring Station")
    plt.xlabel("Monitoring Station")
    plt.ylabel("Average PM2.5 concentration (micrograms per cubic metre)")
    plt.xticks(rotation=45)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    output_file = output_dir / "pm25_station_comparison.png"
    plt.savefig(output_file, dpi=300)
    plt.show()

    print("\nStation comparison saved to:", output_file)
    print("")
def plot_weather_relationships(df, output_dir):
    """
    Create and save scatter plots showing relationships between PM2.5
    and meteorological variables.
    """
    variables = ["TEMP", "DEWP", "PRES", "WSPM"]
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for variable in variables:
        valid_data = df[[variable, "PM2.5"]].dropna()
        sample_size = min(10000, len(valid_data))
        sample_data = valid_data.sample(n=sample_size, random_state=42)

        plt.figure(figsize=(9, 6))
        plt.scatter(sample_data[variable], sample_data["PM2.5"], alpha=0.3, s=10)
        plt.title(f"PM2.5 Concentration vs {variable}")
        plt.xlabel(variable)
        plt.ylabel("PM2.5 concentration (micrograms per cubic metre)")
        plt.grid(alpha=0.3)
        plt.tight_layout()

        output_file = output_dir / f"pm25_vs_{variable.lower()}.png"
        plt.savefig(output_file, dpi=300)
        plt.show()
        plt.close()

        print("\nGraph saved to:", output_file)
        print("")
def check_data_quality(df):
    """
    Check duplicates and missing values before data preparation.
    """
    print("\nDATA QUALITY REPORT")
    print("-------------------")
    duplicate_count = df.duplicated().sum()
    print("Duplicate rows:", duplicate_count)

    missing_pm25 = df["PM2.5"].isnull().sum()
    print("Missing PM2.5 values:", missing_pm25)

    weather_variables = ["TEMP", "DEWP", "PRES", "WSPM"]
    print("\nMissing weather values:")
    print(df[weather_variables].isnull().sum())

    print("\nPM2.5 values above 250:")
    print((df["PM2.5"] > 250).sum())
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data" / "raw"
    
    df = load_data(data_dir)
    inspect_data(df)
    check_data_quality(df)
    figures_dir = project_root / "results" / "figures"
    plot_pm25_histogram(df, figures_dir)
    plot_pm25_boxplot(df, figures_dir)
    plot_monthly_pm25(df, figures_dir)
    plot_station_pm25(df, figures_dir)
    plot_weather_relationships(df, figures_dir)

    processed_dir = project_root / "data" / "processed"
    prepared_df = prepare_data(df, processed_dir)