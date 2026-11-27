from pathlib import Path
import pandas as pd 

def load_data(data_dir):
    """
    Load and combine all monitoring-station CSV files.
    
    Parameters:
    data_dir: str or Path
    It is directory containing the raw CSV files.
    
    Returns:
    pd.DataFrame
    Combined dataset from all monitoring stations.
    """

    data_dir = Path(data_dir)
    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {data_dir}")

    dataframes = []
    for file in csv_files:
        df = pd.read_csv(file)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data" / "raw"

    df = load_data(data_dir)
    print("Dataset successfully loaded")
    print("Shape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst five rows:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())
