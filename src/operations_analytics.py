
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px


STATUS_GROUPS = {
    "Completed": {
        "completed", "complete", "success", "successful",
        "done", "finished", "closed"
    },
    "Pending": {
        "pending", "waiting", "queued", "not started",
        "open", "awaiting"
    },
    "In Progress": {
        "in progress", "in-progress", "processing",
        "ongoing", "started", "running", "working"
    },
    "Failed": {
        "failed", "failure", "error", "errors",
        "rejected", "unsuccessful"
    }
}


def find_column(df, candidates):
    """Find a column using common column-name patterns."""
    for column in df.columns:
        name = str(column).strip().lower().replace("_", " ")
        if any(candidate in name for candidate in candidates):
            return column
    return None


def classify_status(value):
    """Map common status values into standard KPI groups."""
    value = str(value).strip().lower().replace("_", " ")

    for group, values in STATUS_GROUPS.items():
        if value in values:
            return group

    return "Other"


def get_processing_values(df, column):
    """Convert processing-time values into numeric values when possible."""
    if column is None:
        return None

    series = df[column]

    numeric = pd.to_numeric(series, errors="coerce")

    if numeric.notna().any():
        return numeric

    try:
        durations = pd.to_timedelta(series, errors="coerce")
        return durations.dt.total_seconds() / 60
    except Exception:
        return None


def metric_card(label, value, help_text=None):
    st.metric(label=label, value=value, help=help_text)


def render_operations_analytics(df):
    st.title("Operations Analytics")
    st.caption(
        "Interactive operational dashboard with filters, KPIs, "
        "performance charts and AI-assisted data questions."
    )

    if df is None or df.empty:
        st.info("Upload or select a dataset to begin.")
        return

    data = df.copy()

    # Automatically identify useful columns.
    status_col = find_column(
        data, ["status", "state", "result", "outcome"]
    )
    date_col = find_column(
        data, ["date", "created at", "created", "timestamp", "time"]
    )
    duration_col = find_column(
        data, [
            "processing time", "duration", "elapsed time",
            "execution time", "time taken", "cycle time"
        ]
    )

    # Detect date columns from their actual values if the name
    # does not clearly indicate a date.
    if date_col is None:
        for column in data.columns:
            if (
                pd.api.types.is_datetime64_any_dtype(data[column])
                and data[column].notna().any()
            ):
                date_col = column
                break

    if date_col is not None:
        data["_dashguard_date"] = pd.to_datetime(
            data[date_col], errors="coerce"
        )

    if status_col is not None:
        data["_dashguard_status"] = (
            data[status_col].apply(classify_status)
        )

    if duration_col is not None:
        data["_dashguard_duration"] = get_processing_values(
            data, duration_col
        )

    st.markdown("### Filters")

    filtered = data.copy()

    # Date filter.
    if date_col is not None:
        valid_dates = filtered["_dashguard_date"].dropna()

        if not valid_dates.empty:
            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            date_range = st.date_input(
                "Date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="operations_date_filter"
            )

            if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
                start_date, end_date = date_range

                filtered = filtered[
                    filtered["_dashguard_date"].isna()
                    | (
                        filtered["_dashguard_date"].dt.date.between(
                            start_date, end_date
                        )
                    )
                ]

    # Automatically create filters for useful categorical columns.
    categorical_columns = [
        column for column in data.select_dtypes(
            include=["object", "category", "string"]
        ).columns
        if data[column].nunique(dropna=True) <= 50
        and column != status_col
    ]

    filter_columns = categorical_columns[:6]

    if filter_columns:
        filter_cols = st.columns(min(3, len(filter_columns)))

        for index, column in enumerate(filter_columns):
            with filter_cols[index % len(filter_cols)]:
                options = sorted(
                    data[column].dropna().astype(str).unique().tolist()
                )

                selected_values = st.multiselect(
                    str(column),
                    options,
                    default=[],
                    key=f"operations_filter_{index}"
                )

                if selected_values:
                    filtered = filtered[
                        filtered[column].astype(str).isin(selected_values)
                    ]

    # Status filter.
    if status_col is not None:
        status_options = sorted(
            filtered["_dashguard_status"].dropna().unique().tolist()
        )

        selected_statuses = st.multiselect(
            "Status",
            status_options,
            default=status_options,
            key="operations_status_filter"
        )

        filtered = filtered[
            filtered["_dashguard_status"].isin(selected_statuses)
        ]

    if st.button("Reset all filters", key="reset_operations_filters"):
        for key in list(st.session_state.keys()):
            if key.startswith("operations_"):
                del st.session_state[key]
        st.rerun()

    st.divider()

    # KPI calculations always use the filtered dataset.
    total = len(filtered)

    if status_col is not None:
        status_counts = filtered["_dashguard_status"].value_counts()
        completed = int(status_counts.get("Completed", 0))
        pending = int(status_counts.get("Pending", 0))
        in_progress = int(status_counts.get("In Progress", 0))
        failed = int(status_counts.get("Failed", 0))
        success_rate = (completed / total * 100) if total else 0
    else:
        completed = pending = in_progress = failed = None
        success_rate = None

    duration_values = (
        filtered["_dashguard_duration"].dropna()
        if duration_col is not None
        and "_dashguard_duration" in filtered.columns
        and filtered["_dashguard_duration"] is not None
        else pd.Series(dtype=float)
    )

    average_duration = (
        duration_values.mean() if not duration_values.empty else None
    )

    st.markdown("### Key Performance Indicators")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    with kpi1:
        metric_card("Total Records", f"{total:,}")

    with kpi2:
        metric_card(
            "Completed",
            f"{completed:,}" if completed is not None else "Not available"
        )

    with kpi3:
        metric_card(
            "Pending",
            f"{pending:,}" if pending is not None else "Not available"
        )

    with kpi4:
        metric_card(
            "In Progress",
            f"{in_progress:,}" if in_progress is not None else "Not available"
        )

    kpi5, kpi6, kpi7 = st.columns(3)

    with kpi5:
        metric_card(
            "Failed",
            f"{failed:,}" if failed is not None else "Not available"
        )

    with kpi6:
        metric_card(
            "Success Rate",
            f"{success_rate:.1f}%" if success_rate is not None
            else "Not available",
            "Completed records divided by filtered total records."
        )

    with kpi7:
        metric_card(
            "Average Processing Time",
            f"{average_duration:.2f}" if average_duration is not None
            else "Not available",
            (
                "Minutes when values are duration strings; "
                "otherwise uses the numeric column's original unit."
            )
        )

    if status_col is None:
        st.info(
            "No status column was detected. Status KPIs and status charts "
            "will appear when your dataset includes a Status, State, "
            "Result or Outcome column."
        )

    if duration_col is None:
        st.info(
            "No processing-time column was detected. Add a column such as "
            "'Processing Time', 'Duration' or 'Time Taken' to calculate it."
        )

    st.divider()
    st.markdown("### Visual Reports")

    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.markdown("#### Status Distribution")

        if status_col is not None and total:
            counts = (
                filtered["_dashguard_status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Records")
            )

            fig = px.pie(
                counts,
                names="Status",
                values="Records",
                hole=0.48,
                template="plotly_dark"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Status distribution requires a status column.")

    with chart_right:
        st.markdown("#### Records by Category")

        if filter_columns and total:
            category_col = filter_columns[0]
            counts = (
                filtered[category_col]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .head(12)
                .rename_axis(str(category_col))
                .reset_index(name="Records")
            )

            fig = px.bar(
                counts,
                x=str(category_col),
                y="Records",
                template="plotly_dark"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No suitable categorical column was detected.")

    trend_left, trend_right = st.columns(2)

    with trend_left:
        st.markdown("#### Record Trend")

        if date_col is not None and total:
            trend = (
                filtered.dropna(subset=["_dashguard_date"])
                .assign(
                    Period=lambda x: x["_dashguard_date"].dt.date
                )
                .groupby("Period")
                .size()
                .reset_index(name="Records")
            )

            if not trend.empty:
                fig = px.line(
                    trend,
                    x="Period",
                    y="Records",
                    markers=True,
                    template="plotly_dark"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No valid dates are available for the selected filters.")
        else:
            st.info("A date column is required for a time trend.")

    with trend_right:
        st.markdown("#### Processing Time Distribution")

        if (
            duration_col is not None
            and "_dashguard_duration" in filtered.columns
            and filtered["_dashguard_duration"].notna().any()
        ):
            fig = px.histogram(
                filtered,
                x="_dashguard_duration",
                nbins=20,
                template="plotly_dark",
                labels={"_dashguard_duration": str(duration_col)}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No usable processing-time values are available.")

    st.divider()
    st.markdown("### Filtered Records")
    st.caption(f"Showing {len(filtered):,} records after applying filters.")

    display_data = filtered.drop(
        columns=[
            "_dashguard_date",
            "_dashguard_status",
            "_dashguard_duration"
        ],
        errors="ignore"
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Filtered Dataset",
        data=display_data.to_csv(index=False).encode("utf-8"),
        file_name="dashguard_filtered_dataset.csv",
        mime="text/csv",
        key="download_filtered_operations"
    )

    st.divider()
    st.markdown("### Ask AI About Filtered Data")

    question = st.text_area(
        "Ask a question about the records currently shown above",
        placeholder=(
            "Example: Analyze the filtered records.\n"
            "Which category has the most failures?"
        ),
        key="operations_ai_question"
    )

    if st.button("Analyze Filtered Data", key="operations_ai_button"):
        if not question.strip():
            st.warning("Please enter a question.")
        elif filtered.empty:
            st.warning("There are no records in the current filter selection.")
        else:
            try:
                from ai_assistant import analyze_question

                with st.spinner("Analyzing filtered data..."):
                    answer = analyze_question(
                        filtered.drop(
                            columns=[
                                "_dashguard_date",
                                "_dashguard_status",
                                "_dashguard_duration"
                            ],
                            errors="ignore"
                        ),
                        question
                    )

                st.markdown("#### Analysis")
                st.write(answer)

            except Exception as error:
                st.error(f"AI analysis failed: {error}")

    st.caption(
        "AI questions use only the filtered records displayed in this page. "
        "Status and processing-time KPIs are shown only when suitable columns "
        "exist in the uploaded dataset."
    )
