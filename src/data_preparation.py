from pathlib import Path
import pandas as pd

def prepare_data(df, output_dir):
    """
    Prepare the air quality dataset for further analysis and modelling.
    """
    prepared_df = df.copy()
    prepared_df["datetime"] = pd.to_datetime(
        prepared_df[["year", "month", "day", "hour"]]
    )

    season_mapping = {
        12: "Winter",
        1: "Winter",
        2: "Winter", 
        3: "Spring",
        4: "Spring",
        5: "Spring",
        6: "Summer",
        7: "Summer",
        8: "Summer",
        9: "Autumn",
        10: "Autumn",
        11: "Autumn"
    }
    prepared_df["season"] = prepared_df["month"].map(season_mapping)
    prepared_df = prepared_df.dropna(subset=["PM2.5"])
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "air_quality_prepared.csv"
    prepared_df.to_csv(output_file, index=False)

    print("\nDATA PREPARATION")
    print("----------------")
    print("Prepared dataset shape:", prepared_df.shape)
    print("Missing PM2.5 values:", prepared_df["PM2.5"].isnull().sum())
    print("\nPrepared dataset saved to:", output_file)
    print("") 
    
    return prepared_df