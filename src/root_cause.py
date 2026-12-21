
import pandas as pd


def analyze_root_cause(data):
    data = data.copy()

    expected = pd.to_numeric(
        data["Expected price"], errors="coerce"
    )

    actual = pd.to_numeric(
        data["Actual price"], errors="coerce"
    )

    valid = expected.notna() & actual.notna()

    data = data.loc[valid].copy()

    data["Price Difference"] = (
        expected.loc[valid] - actual.loc[valid]
    )

    dimensions = [
        "Region",
        "Plan",
        "Segment",
        "Channel"
    ]

    analysis = {}

    for dimension in dimensions:

        if dimension not in data.columns:
            continue

        grouped = (
            data.groupby(
                dimension,
                dropna=False
            )
            .agg(
                total_price_difference=(
                    "Price Difference", "sum"
                ),
                record_count=(
                    "Price Difference", "count"
                )
            )
            .reset_index()
        )

        analysis[dimension] = grouped.to_dict(
            orient="records"
        )

    return analysis


if __name__ == "__main__":
    from data_fetcher import load_data

    try:
        df = load_data()
        results = analyze_root_cause(df)

        print("\nDASHGUARD ROOT-CAUSE ANALYSIS")
        print("=============================")

        for dimension, records in results.items():
            print(f"\n{dimension}:")

            for record in records:
                print(record)

    except Exception as error:
        print("Root-cause analysis error:", error)

