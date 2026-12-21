
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "sampledata.csv"


def load_data(file_path=DATA_FILE):
    """Load the DashGuard CSV dataset."""

    if not Path(file_path).exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    if data.empty:
        raise ValueError("The dataset is empty.")

    return data


if __name__ == "__main__":
    try:
        df = load_data()

        print("\nDASHGUARD DATA FETCHER")
        print("======================")
        print("Dataset loaded successfully.")
        print("Total records:", len(df))
        print("\nColumns:")
        print(list(df.columns))
        print("\nDataset preview:")
        print(df.head())

    except Exception as error:
        print("Data loading error:", error)
