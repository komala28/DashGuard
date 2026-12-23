
import pandas as pd


def profile_dataset(df):
    """Generate a comprehensive dataset profile."""

    if df is None or df.empty:
        return {
            "error": "Dataset is empty."
        }

    total_rows = len(df)
    total_columns = len(df.columns)

    # Missing values
    missing_values = df.isnull().sum()

    missing_summary = pd.DataFrame({
        "Column": missing_values.index,
        "Missing Values": missing_values.values,
        "Missing Percentage": (
            missing_values.values / total_rows * 100
        ).round(2)
    })

    # Duplicate records
    duplicate_count = int(df.duplicated().sum())

    # Data types
    data_types = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Unique Values": [
            int(df[col].nunique()) for col in df.columns
        ]
    })

    # Numerical statistics
    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    if len(numerical_columns) > 0:
        numerical_summary = (
            df[numerical_columns]
            .describe()
            .round(2)
        )
    else:
        numerical_summary = pd.DataFrame()

    # Categorical statistics
    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns

    categorical_summary = {}

    for column in categorical_columns:
        categorical_summary[column] = (
            df[column]
            .value_counts(dropna=False)
            .head(10)
            .to_dict()
        )

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "duplicate_rows": duplicate_count,
        "missing_cells": int(missing_values.sum()),
        "missing_summary": missing_summary,
        "data_types": data_types,
        "numerical_summary": numerical_summary,
        "categorical_summary": categorical_summary
    }


def get_data_quality_score(profile):
    """Calculate a simple data quality score."""

    if "error" in profile:
        return 0

    total_cells = (
        profile["total_rows"] * profile["total_columns"]
    )

    if total_cells == 0:
        return 0

    missing_penalty = (
        profile["missing_cells"] / total_cells
    ) * 100

    duplicate_penalty = (
        profile["duplicate_rows"] /
        profile["total_rows"]
    ) * 100

    score = 100 - missing_penalty - duplicate_penalty

    return round(max(0, min(100, score)), 2)
