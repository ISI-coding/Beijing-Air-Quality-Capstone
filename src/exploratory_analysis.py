from pathlib import Path
from data_loader import load_data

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

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data" / "raw"
    
    df = load_data(data_dir)
    inspect_data(df)
