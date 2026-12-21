
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_ROOT / "data" / "sampledata.csv"
STATUS_FILE = PROJECT_ROOT / "database" / "refresh_status.json"


def simulate_tableau_refresh():
    """Simulate a Tableau dashboard data refresh."""

    if not DATA_FILE.exists():
        raise FileNotFoundError("Sample dataset not found.")

    data = pd.read_csv(DATA_FILE)

    refresh_time = datetime.now(timezone.utc)

    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)

    status = {
        "source": "Tableau Simulator",
        "status": "SUCCESS",
        "last_refresh": refresh_time.isoformat(),
        "total_records": len(data)
    }

    with open(STATUS_FILE, "w", encoding="utf-8") as file:
        json.dump(status, file, indent=4)

    print("Simulated Tableau refresh completed.")
    print("Refresh time:", refresh_time.isoformat())
    print("Records retrieved:", len(data))

    return data, status


if __name__ == "__main__":
    simulate_tableau_refresh()
