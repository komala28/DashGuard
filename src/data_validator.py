
import pandas as pd


REQUIRED_COLUMNS = [
    "Region",
    "Plan",
    "Segment",
    "Channel",
    "Expected price",
    "Actual price"
]


def validate_data(data):
    issues = []

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        return [
            "Missing required columns: "
            + ", ".join(missing_columns)
        ]

    # Check missing values
    for column in REQUIRED_COLUMNS:
        missing_count = data[column].isna().sum()

        if missing_count:
            issues.append(
                f"{column}: {missing_count} missing values"
            )

    # Check price formats and values
    for column in ["Expected price", "Actual price"]:

        numeric = pd.to_numeric(
            data[column], errors="coerce"
        )

        invalid_format = (
            data[column].notna() & numeric.isna()
        )

        if invalid_format.sum():
            issues.append(
                f"{column}: {invalid_format.sum()} "
                "non-numeric values"
            )

        invalid_prices = numeric.notna() & (numeric <= 0)

        if invalid_prices.sum():
            issues.append(
                f"{column}: "
                f"{invalid_prices.sum()} zero or negative prices"
            )

    # Check duplicate rows
    duplicate_count = data.duplicated().sum()

    if duplicate_count:
        issues.append(
            f"Duplicate records: {duplicate_count}"
        )

    # Check price differences
    expected = pd.to_numeric(
        data["Expected price"], errors="coerce"
    )

    actual = pd.to_numeric(
        data["Actual price"], errors="coerce"
    )

    comparable = (
        expected.notna()
        & actual.notna()
        & (expected > 0)
        & (actual > 0)
    )

    difference_count = (
        (expected[comparable] != actual[comparable]).sum()
    )

    if difference_count:
        issues.append(
            f"Price differences requiring investigation: "
            f"{difference_count} records"
        )

    return issues


if __name__ == "__main__":
    from data_fetcher import load_data

    try:
        df = load_data()
        results = validate_data(df)

        print("\nDASHGUARD DATA VALIDATION")
        print("=========================")

        if results:
            for issue in results:
                print("WARNING:", issue)
        else:
            print("No data quality issues found.")

    except Exception as error:
        print("Validation error:", error)

