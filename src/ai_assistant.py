
import pandas as pd
import re


def analyze_question(df, question):
    """Answer questions using the actual uploaded dataset."""

    if df is None or df.empty:
        return "Please upload a dataset first."

    if not question or not question.strip():
        return "Please enter a question."

    q = question.lower().strip()

    # Dataset overview
    if any(word in q for word in [
        "overview", "summary", "describe dataset",
        "dataset information"
    ]):
        return (
            f"Your dataset contains {len(df)} rows "
            f"and {len(df.columns)} columns.\n\n"
            f"Columns: {', '.join(map(str, df.columns))}\n\n"
            f"Duplicate rows: {df.duplicated().sum()}\n"
            f"Missing values: {df.isnull().sum().sum()}"
        )

    # Missing values
    if any(word in q for word in [
        "missing", "null", "empty values", "blank values"
    ]):
        missing = df.isnull().sum()
        missing = missing[missing > 0]

        if missing.empty:
            return "Excellent! No missing values were found."

        return (
            "Missing values by column:\n\n"
            + missing.to_string()
        )

    # Duplicate records
    if any(word in q for word in [
        "duplicate", "repeated rows", "duplicate records"
    ]):
        count = int(df.duplicated().sum())

        return f"Your dataset contains {count} duplicate rows."

    # Numerical columns
    if any(word in q for word in [
        "numerical", "numeric columns", "number columns"
    ]):
        columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        return (
            "Numerical columns:\n"
            + (", ".join(columns) if columns else "None found.")
        )

    # Categorical columns
    if any(word in q for word in [
        "categorical", "text columns", "object columns"
    ]):
        columns = df.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist()

        return (
            "Categorical columns:\n"
            + (", ".join(columns) if columns else "None found.")
        )

    # Column-specific questions
    for column in df.columns:

        col_name = str(column).lower()

        if col_name in q:

            series = df[column]

            if any(word in q for word in [
                "average", "mean"
            ]):
                if pd.api.types.is_numeric_dtype(series):
                    return (
                        f"Average {column}: "
                        f"{series.mean():,.2f}"
                    )

            if "median" in q:
                if pd.api.types.is_numeric_dtype(series):
                    return (
                        f"Median {column}: "
                        f"{series.median():,.2f}"
                    )

            if any(word in q for word in [
                "maximum", "highest", "largest", "max"
            ]):
                if pd.api.types.is_numeric_dtype(series):
                    return (
                        f"Maximum {column}: "
                        f"{series.max():,.2f}"
                    )

            if any(word in q for word in [
                "minimum", "lowest", "smallest", "min"
            ]):
                if pd.api.types.is_numeric_dtype(series):
                    return (
                        f"Minimum {column}: "
                        f"{series.min():,.2f}"
                    )

            if "unique" in q:
                return (
                    f"Unique values in {column}: "
                    f"{series.nunique()}"
                )

            if "top" in q or "most common" in q:
                return (
                    f"Most common values in {column}:\n"
                    + series.value_counts().head(5).to_string()
                )

    # General statistical summary
    if any(word in q for word in [
        "statistics", "statistical summary",
        "describe", "distribution"
    ]):
        numeric = df.select_dtypes(include="number")

        if numeric.empty:
            return "No numerical columns are available."

        return numeric.describe().round(2).to_string()

    # Data types
    if "data type" in q or "dtypes" in q:
        return df.dtypes.astype(str).to_string()

    return (
        "I could not identify that question yet.\n\n"
        "Try asking:\n"
        "- Give me a dataset overview.\n"
        "- Which columns have missing values?\n"
        "- Find duplicate records.\n"
        "- What is the average Salary?\n"
        "- Find the highest Sales.\n"
        "- Show numerical columns.\n"
        "- Give me statistical summary."
    )


def get_suggested_questions(df):
    """Generate questions based on available columns."""

    if df is None or df.empty:
        return []

    questions = [
        "Give me a dataset overview.",
        "Which columns have missing values?",
        "Find duplicate records.",
        "Give me statistical summary."
    ]

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    for column in numeric_columns[:3]:
        questions.append(f"What is the average {column}?")
        questions.append(f"Find the highest {column}.")

    return questions
