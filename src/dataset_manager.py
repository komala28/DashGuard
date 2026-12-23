
import pandas as pd

from database import (
    register_uploaded_dataset,
    get_datasets
)


def register_dataset(uploaded_file, dataframe):
    """Save uploaded dataset information."""

    return register_uploaded_dataset(
        uploaded_file,
        dataframe
    )


def get_dataset_history():
    """Return dataset history as a DataFrame."""

    datasets = get_datasets()

    if not datasets:
        return pd.DataFrame(
            columns=[
                "id",
                "filename",
                "file_type",
                "file_size",
                "row_count",
                "column_count",
                "uploaded_at"
            ]
        )

    df = pd.DataFrame(datasets)

    df["file_size_kb"] = (
        df["file_size"].fillna(0) / 1024
    ).round(2)

    return df


def get_dataset_summary():
    """Return summary statistics for uploaded datasets."""

    df = get_dataset_history()

    return {
        "total_datasets": len(df),
        "total_rows": int(df["row_count"].fillna(0).sum()),
        "total_columns": int(df["column_count"].fillna(0).sum())
    }
