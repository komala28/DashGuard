
import pandas as pd


def detect_anomalies(data, threshold=10):
    data = data.copy()

    required = ["Expected price", "Actual price"]

    if not all(column in data.columns for column in required):
        raise ValueError("Required price columns are missing.")

    data["Expected price"] = pd.to_numeric(
        data["Expected price"], errors="coerce"
    )

    data["Actual price"] = pd.to_numeric(
        data["Actual price"], errors="coerce"
    )

    valid = (
        data["Expected price"].notna()
        & data["Actual price"].notna()
        & (data["Expected price"] > 0)
        & (data["Actual price"] > 0)
    )

    data = data.loc[valid].copy()

    data["Deviation %"] = (
        (data["Expected price"] - data["Actual price"])
        / data["Expected price"]
    ) * 100

    anomalies = data[
        data["Deviation %"].abs() > threshold
    ]

    results = []

    for index, row in anomalies.iterrows():
        results.append({
            "row_number": int(index) + 2,
            "Region": row.get("Region"),
            "Plan": row.get("Plan"),
            "Segment": row.get("Segment"),
            "Channel": row.get("Channel"),
            "Expected price": float(row["Expected price"]),
            "Actual price": float(row["Actual price"]),
            "Deviation percentage": round(
                float(row["Deviation %"]), 2
            )
        })

    return results


if __name__ == "__main__":
    from data_fetcher import load_data

    try:
        df = load_data()
        results = detect_anomalies(df)

        print("\nDASHGUARD ANOMALY DETECTION")
        print("===========================")

        if results:
            for anomaly in results:
                print(anomaly)
        else:
            print("No unusual price movements detected.")

    except Exception as error:
        print("Anomaly detection error:", error)
