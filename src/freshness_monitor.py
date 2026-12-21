
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta

PROJECT_ROOT = Path(__file__).resolve().parent.parent

STATUS_FILE = (
    PROJECT_ROOT / "database" / "refresh_status.json"
)

def check_data_freshness(max_age_hours=24):

    if not STATUS_FILE.exists():
        return {
            "status": "ERROR",
            "message": "Refresh status file not found."
        }

    try:
        with open(STATUS_FILE, "r", encoding="utf-8") as file:
            refresh_data = json.load(file)

        last_refresh = datetime.fromisoformat(
            refresh_data["last_refresh"]
        )

        current_time = datetime.now(timezone.utc)

        if last_refresh.tzinfo is None:
            last_refresh = last_refresh.replace(
                tzinfo=timezone.utc
            )

        age = current_time - last_refresh
        max_age = timedelta(hours=max_age_hours)

        if age > max_age:
            return {
                "status": "STALE",
                "message": "Dashboard data is outdated.",
                "last_refresh": last_refresh.isoformat(),
                "age_hours": round(age.total_seconds() / 3600, 2)
            }

        return {
            "status": "FRESH",
            "message": "Dashboard data is up to date.",
            "last_refresh": last_refresh.isoformat(),
            "age_hours": round(age.total_seconds() / 3600, 2)
        }

    except (KeyError, ValueError, json.JSONDecodeError) as error:
        return {
            "status": "ERROR",
            "message": f"Invalid refresh information: {error}"
        }

if __name__ == "__main__":

    result = check_data_freshness()

    print("\nDASHGUARD DATA FRESHNESS")
    print("========================")

    for key, value in result.items():
        print(f"{key}: {value}")
