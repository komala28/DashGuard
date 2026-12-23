
import pandas as pd


def get_cleaning_report(df):
    """Identify data quality issues before cleaning."""

    if df is None or df.empty:
        return {"error": "Dataset is empty."}

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns_with_missing": (
            df.columns[df.isnull().any()].tolist()
        ),
        "columns_with_duplicates": (
            df.columns[df.duplicated().any()].tolist()
        )
    }


def remove_duplicates(df):
    """Remove duplicate rows."""

    return df.drop_duplicates().copy()


def fill_missing_values(df, numerical_method="median"):
    """Fill missing values without modifying original data."""

    cleaned_df = df.copy()

    numerical_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns

    categorical_columns = cleaned_df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns

    # Fill numerical columns
    for column in numerical_columns:

        if cleaned_df[column].isnull().any():

            if numerical_method == "mean":
                fill_value = cleaned_df[column].mean()

            else:
                fill_value = cleaned_df[column].median()

            if pd.notna(fill_value):
                cleaned_df[column] = (
                    cleaned_df[column].fillna(fill_value)
                )

    # Fill categorical columns
    for column in categorical_columns:

        if cleaned_df[column].isnull().any():

            mode_values = cleaned_df[column].mode()

            if not mode_values.empty:
                cleaned_df[column] = (
                    cleaned_df[column].fillna(mode_values.iloc[0])
                )

    return cleaned_df


def remove_missing_rows(df):
    """Remove rows containing missing values."""

    return df.dropna().copy()


def convert_data_types(df):
    """Attempt safe conversion of object columns to numeric."""

    cleaned_df = df.copy()

    for column in cleaned_df.select_dtypes(
        include=["object"]
    ).columns:

        converted = pd.to_numeric(
            cleaned_df[column],
            errors="coerce"
        )

        original_non_missing = cleaned_df[column].notna().sum()
        converted_non_missing = converted.notna().sum()

        # Convert only when every existing non-null value converts
        if (
            original_non_missing > 0
            and original_non_missing == converted_non_missing
        ):
            cleaned_df[column] = converted

    return cleaned_df


def clean_dataset(
    df,
    remove_duplicates_enabled=True,
    fill_missing_enabled=True,
    numerical_method="median",
    convert_types_enabled=False
):
    """Run selected cleaning operations."""

    if df is None or df.empty:
        raise ValueError("Cannot clean an empty dataset.")

    original_df = df.copy()

    cleaned_df = df.copy()

    if remove_duplicates_enabled:
        cleaned_df = remove_duplicates(cleaned_df)

    if fill_missing_enabled:
        cleaned_df = fill_missing_values(
            cleaned_df,
            numerical_method=numerical_method
        )

    if convert_types_enabled:
        cleaned_df = convert_data_types(cleaned_df)

    return {
        "original_rows": len(original_df),
        "cleaned_rows": len(cleaned_df),
        "original_missing": int(
            original_df.isnull().sum().sum()
        ),
        "cleaned_missing": int(
            cleaned_df.isnull().sum().sum()
        ),
        "original_duplicates": int(
            original_df.duplicated().sum()
        ),
        "cleaned_duplicates": int(
            cleaned_df.duplicated().sum()
        ),
        "cleaned_data": cleaned_df
    }
