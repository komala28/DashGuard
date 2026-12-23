
import pandas as pd

from data_profiler import (
    profile_dataset,
    get_data_quality_score
)

from data_cleaner import clean_dataset

from dataset_manager import register_dataset

from database import save_analysis


def detect_numeric_outliers(df):
    """Detect numerical outliers using the IQR method."""

    anomalies = []

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        values = df[column].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        outlier_indices = values[
            (values < lower_limit) |
            (values > upper_limit)
        ].index

        for index in outlier_indices:
            anomalies.append({
                "row_index": int(index),
                "column": str(column),
                "value": float(df.loc[index, column]),
                "lower_limit": float(lower_limit),
                "upper_limit": float(upper_limit)
            })

    return anomalies


def run_agent_analysis(
    uploaded_file,
    original_df,
    numerical_method="median"
):
    """
    Main DashGuard agent workflow.

    Original dataset remains unchanged.
    Cleaning happens on a separate copy.
    """

    if original_df is None or original_df.empty:
        raise ValueError("Please upload a non-empty dataset.")

    # STEP 1: Save dataset information
    dataset_id = register_dataset(
        uploaded_file,
        original_df
    )

    # STEP 2: Profile original dataset
    original_profile = profile_dataset(original_df)

    # STEP 3: Automatically clean a separate copy
    cleaning_result = clean_dataset(
        original_df,
        remove_duplicates_enabled=True,
        fill_missing_enabled=True,
        numerical_method=numerical_method,
        convert_types_enabled=False
    )

    cleaned_df = cleaning_result["cleaned_data"]

    # STEP 4: Profile cleaned dataset
    cleaned_profile = profile_dataset(cleaned_df)

    # STEP 5: Calculate quality score
    quality_score = get_data_quality_score(
        cleaned_profile
    )

    # STEP 6: Detect anomalies in cleaned data
    anomalies = detect_numeric_outliers(cleaned_df)

    # STEP 7: Prepare analysis summary
    analysis_summary = {
        "dataset_id": dataset_id,
        "original_rows": len(original_df),
        "cleaned_rows": len(cleaned_df),
        "total_columns": len(cleaned_df.columns),
        "original_missing_values": int(
            original_df.isnull().sum().sum()
        ),
        "remaining_missing_values": int(
            cleaned_df.isnull().sum().sum()
        ),
        "original_duplicates": int(
            original_df.duplicated().sum()
        ),
        "remaining_duplicates": int(
            cleaned_df.duplicated().sum()
        ),
        "quality_score": quality_score,
        "anomaly_count": len(anomalies),
        "anomalies": anomalies
    }

    # STEP 8: Save analysis history
    save_analysis(
        dataset_id,
        "automatic_agent_analysis",
        analysis_summary
    )

    return {
        "dataset_id": dataset_id,
        "original_data": original_df.copy(),
        "cleaned_data": cleaned_df,
        "original_profile": original_profile,
        "cleaned_profile": cleaned_profile,
        "cleaning_report": cleaning_result,
        "quality_score": quality_score,
        "anomalies": anomalies,
        "summary": analysis_summary
    }
