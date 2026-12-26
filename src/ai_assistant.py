
import pandas as pd
import requests


def local_analyze_question(df, question):
    """Analyze the actual uploaded dataset using Python."""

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
            f"Dataset Overview\n\n"
            f"Rows: {len(df)}\n"
            f"Columns: {len(df.columns)}\n"
            f"Column names: {', '.join(map(str, df.columns))}\n"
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

        return "Missing values by column:\n\n" + missing.to_string()

    # Duplicate records
    if any(word in q for word in [
        "duplicate", "repeated rows", "duplicate records"
    ]):
        return f"Your dataset contains {int(df.duplicated().sum())} duplicate rows."

    # Numerical columns
    if any(word in q for word in [
        "numerical", "numeric columns", "number columns"
    ]):
        columns = df.select_dtypes(include="number").columns.tolist()
        return "Numerical columns:\n" + (
            ", ".join(map(str, columns)) if columns else "None found."
        )

    # Categorical columns
    if any(word in q for word in [
        "categorical", "text columns", "object columns"
    ]):
        columns = df.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist()

        return "Categorical columns:\n" + (
            ", ".join(map(str, columns)) if columns else "None found."
        )

    # Column-specific analysis
    for column in df.columns:
        if str(column).lower() not in q:
            continue

        series = df[column]

        if any(word in q for word in ["average", "mean"]):
            if pd.api.types.is_numeric_dtype(series):
                return f"Average {column}: {series.mean():,.2f}"

        if "median" in q:
            if pd.api.types.is_numeric_dtype(series):
                return f"Median {column}: {series.median():,.2f}"

        if any(word in q for word in [
            "maximum", "highest", "largest", "max"
        ]):
            if pd.api.types.is_numeric_dtype(series):
                return f"Maximum {column}: {series.max():,.2f}"

        if any(word in q for word in [
            "minimum", "lowest", "smallest", "min"
        ]):
            if pd.api.types.is_numeric_dtype(series):
                return f"Minimum {column}: {series.min():,.2f}"

        if "unique" in q:
            return f"Unique values in {column}: {series.nunique()}"

        if "top" in q or "most common" in q:
            return (
                f"Most common values in {column}:\n"
                + series.value_counts().head(5).to_string()
            )

    # Statistical summary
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

    return "This question needs more advanced analysis. Trying the AI Agent..."


def build_dataset_context(df):
    """Build a safe summary of the uploaded dataset."""

    numeric = df.select_dtypes(include="number")

    context = {
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "columns": [
            {
                "name": str(col),
                "data_type": str(df[col].dtype),
                "missing_values": int(df[col].isnull().sum()),
                "unique_values": int(df[col].nunique())
            }
            for col in df.columns
        ],
        "duplicate_records": int(df.duplicated().sum()),
        "total_missing_values": int(df.isnull().sum().sum()),
        "numeric_summary": (
            numeric.describe().round(2).to_string()
            if not numeric.empty
            else "No numerical columns available."
        )
    }

    return context


def analyze_question(
    df,
    question,
    webhook_url=None,
    api_key=None
):
    """
    Analyze the dataset locally and optionally use
    the n8n Gemini AI Agent for advanced answers.
    """

    if df is None or df.empty:
        return "Please upload a dataset first."

    if not question or not question.strip():
        return "Please enter a question."

    # Always prepare a local Python answer first.
    local_answer = local_analyze_question(df, question)

    # Use local analysis if n8n credentials are unavailable.
    if not webhook_url or not api_key:
        return local_answer

    try:
        context = build_dataset_context(df)

        context["local_analysis"] = local_answer

        payload = {
            "message": question,
            "context": context
        }

        response = requests.post(
            webhook_url,
            headers={
                "X-DashGuard-Key": api_key
            },
            json=payload,
            timeout=90
        )

        response.raise_for_status()

        result = response.json()

        ai_answer = (
            result.get("reply")
            or result.get("output")
        )

        if ai_answer:
            return str(ai_answer)

        return local_answer

    except requests.exceptions.RequestException:
        return (
            local_answer
            + "\n\nNote: n8n AI Agent is currently unavailable. "
            "Showing local Python analysis instead."
        )

    except (ValueError, TypeError, AttributeError):
        return (
            local_answer
            + "\n\nNote: Could not process the AI response. "
            "Showing local Python analysis instead."
        )


def get_suggested_questions(df):
    """Generate questions based on available columns."""

    if df is None or df.empty:
        return []

    questions = [
        "Give me a dataset overview.",
        "Which columns have missing values?",
        "Find duplicate records.",
        "Give me statistical summary.",
        "Show numerical columns.",
        "Show categorical columns."
    ]

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    for column in numeric_columns[:3]:
        questions.append(f"What is the average {column}?")
        questions.append(f"Find the highest {column}.")
        questions.append(f"Find the lowest {column}.")

    return questions

