
from ai_assistant import analyze_question, get_suggested_questions
import requests
import sys
import json
import io
import traceback
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

APP_NAME = "DashGuard AI"
APP_VERSION = "2.0"

# Existing project integrations
try:
    from data_fetcher import load_data
except ImportError:
    load_data = None

try:
    from data_validator import validate_data
except ImportError:
    validate_data = None

try:
    from anomaly_detector import detect_anomalies
except ImportError:
    detect_anomalies = None

try:
    from root_cause import analyze_root_cause
except ImportError:
    analyze_root_cause = None

try:
    from alert_manager import generate_alerts, save_alerts
except ImportError:
    generate_alerts = None
    save_alerts = None


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="DashGuard AI | Enterprise Analytics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 3. PROFESSIONAL ENTERPRISE CSS
# ============================================================

st.markdown("""
<style>

/* Main application */

.stApp {
    background: #0B1120;
    color: #E5E7EB;
}

[data-testid="stHeader"] {
    background: #0B1120;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263247;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

/* Typography */

h1, h2, h3, h4 {
    color: #F1F5F9 !important;
    font-weight: 650 !important;
}

p, label, span {
    color: #CBD5E1;
}

small {
    color: #94A3B8;
}

/* Containers */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #111B2E;
    border: 1px solid #26364D;
    border-radius: 12px;
}

/* KPI cards */

.kpi-card {
    background: linear-gradient(
        145deg,
        #17243A,
        #111B2E
    );
    border: 1px solid #293B55;
    border-radius: 13px;
    padding: 20px;
    min-height: 115px;
}

.kpi-label {
    color: #94A3B8;
    font-size: 13px;
    margin-bottom: 12px;
}

.kpi-value {
    color: #F8FAFC;
    font-size: 28px;
    font-weight: 700;
}

.kpi-caption {
    color: #60A5FA;
    font-size: 11px;
    margin-top: 5px;
}

/* Section cards */

.section-card {
    background: #111B2E;
    border: 1px solid #26364D;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 12px;
}

/* Buttons */

.stButton > button {
    background: #2563EB;
    color: #FFFFFF;
    border: 1px solid #3B82F6;
    border-radius: 8px;
    font-weight: 600;
    min-height: 42px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #1D4ED8;
    border-color: #60A5FA;
    color: #FFFFFF;
}

/* Download buttons */

.stDownloadButton > button {
    background: #17243A;
    border: 1px solid #334966;
    color: #E2E8F0;
    border-radius: 8px;
}

/* Inputs */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #111B2E;
    color: #F8FAFC;
    border-color: #334155;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background: #111B2E;
    border: 1px dashed #3B82F6;
    border-radius: 12px;
    padding: 15px;
}

/* Dataframes */

[data-testid="stDataFrame"] {
    border: 1px solid #26364D;
    border-radius: 10px;
}

/* Dividers */

hr {
    border-color: #26364D;
}

/* Sidebar branding */

.brand-title {
    color: #F8FAFC;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

.brand-subtitle {
    color: #60A5FA;
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 700;
}

/* Status labels */

.status-good {
    color: #34D399;
    font-weight: 700;
}

.status-warning {
    color: #FBBF24;
    font-weight: 700;
}

.status-critical {
    color: #F87171;
    font-weight: 700;
}

/* Footer */

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 4. SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "uploaded_df": None,
    "uploaded_filename": None,
    "active_source": "Uploaded Dataset",
    "validation_result": None,
    "anomaly_result": None,
    "root_cause_result": None,
    "alerts_result": None,
    "analysis_timestamp": None,
    "assistant_history": [],
    "default_df": None
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 5. UTILITY FUNCTIONS
# ============================================================

def safe_display(value):
    """Convert analysis output into readable text."""

    if value is None:
        return "No results available."

    if isinstance(value, pd.DataFrame):
        return value.to_string(index=False)

    if isinstance(value, pd.Series):
        return value.to_string()

    if isinstance(value, (dict, list, tuple)):
        try:
            return json.dumps(
                value,
                indent=2,
                default=str
            )
        except Exception:
            return str(value)

    return str(value)


def metric_card(title, value, caption=""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_section_title(title, description=None):
    st.markdown(f"## {title}")

    if description:
        st.caption(description)


def load_uploaded_file(uploaded_file):

    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):

        return pd.read_csv(uploaded_file)

    elif filename.endswith(".xlsx"):

        return pd.read_excel(
            uploaded_file,
            engine="openpyxl"
        )

    elif filename.endswith(".xls"):

        return pd.read_excel(
            uploaded_file,
            engine="xlrd"
        )

    elif filename.endswith(".json"):

        return pd.read_json(uploaded_file)

    else:

        raise ValueError("Unsupported file format.")


def get_default_dataset():

    if st.session_state.default_df is not None:
        return st.session_state.default_df

    if load_data is None:
        return None

    try:

        result = load_data()

        if isinstance(result, pd.DataFrame):

            st.session_state.default_df = result

            return result

        st.warning(
            "The default data loader did not return a DataFrame."
        )

    except Exception as error:

        st.warning(
            f"Default dataset could not be loaded: {error}"
        )

    return None


def get_active_dataset():

    if st.session_state.active_source == "Uploaded Dataset":

        return st.session_state.uploaded_df

    return get_default_dataset()


def prepare_json_download(data):

    return json.dumps(
        data,
        indent=4,
        default=str
    ).encode("utf-8")


def prepare_quality_report(df):

    report = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2),
        "Unique Values": df.nunique().values
    })

    return report


def run_module(function, df, module_name):

    if function is None:

        st.error(
            f"{module_name} module is unavailable. "
            "Check its Python import and function name."
        )

        return None

    try:

        return function(df)

    except Exception as error:

        st.error(
            f"{module_name} failed: {error}"
        )

        with st.expander("Technical error details"):

            st.code(traceback.format_exc())

        return None


def display_result(result):

    if result is None:
        st.info("No results available.")
        return

    if isinstance(result, pd.DataFrame):

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True
        )

    elif isinstance(result, pd.Series):

        st.dataframe(
            result.to_frame(),
            use_container_width=True
        )

    elif isinstance(result, dict):

        st.json(result)

    elif isinstance(result, (list, tuple)):

        st.code(safe_display(result))

    else:

        st.write(result)


# ============================================================
# 6. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand-title">🛡️ DashGuard AI</div>
        <div class="brand-subtitle">
            ENTERPRISE ANALYTICS PLATFORM
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("WORKSPACE")

    pages = [
        "Executive Overview",
        "Data Workspace",
        "Data Quality",
        "Anomaly Intelligence",
        "Root Cause Analysis",
        "Alert Center",
        "AI Data Assistant",
        "Reports & Exports"
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("DATA SOURCE")

    source_options = []

    if st.session_state.uploaded_df is not None:
        source_options.append("Uploaded Dataset")

    if load_data is not None:
        source_options.append("Default Dataset")

    if not source_options:
        source_options = ["Uploaded Dataset"]

    if st.session_state.active_source not in source_options:
        st.session_state.active_source = source_options[0]

    selected_source = st.selectbox(
        "Select dataset",
        source_options,
        index=source_options.index(
            st.session_state.active_source
        )
    )

    if selected_source != st.session_state.active_source:

        st.session_state.active_source = selected_source

        st.session_state.validation_result = None
        st.session_state.anomaly_result = None
        st.session_state.root_cause_result = None
        st.session_state.alerts_result = None

        st.rerun()

    st.divider()

    st.caption("SYSTEM INFORMATION")

    st.markdown(
        f"""
        <div style="font-size:12px;color:#94A3B8;">
            Version: {APP_VERSION}<br>
            Environment: Local<br>
            Mode: Enterprise Analytics<br>
            Status: Active
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("DashGuard AI © 2026")


# ============================================================
# 7. HEADER
# ============================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.markdown(
        """
        <div style="padding-bottom:5px;">
            <span style="
                color:#60A5FA;
                font-size:11px;
                font-weight:700;
                letter-spacing:2px;
            ">
                INTELLIGENT DATA OPERATIONS
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

with header_col2:

    st.markdown(
        f"""
        <div style="
            text-align:right;
            color:#94A3B8;
            font-size:12px;
            padding-top:10px;
        ">
            {datetime.now().strftime("%d %b %Y")}
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# ============================================================
# 8. GET ACTIVE DATASET
# ============================================================

df = get_active_dataset()


# ============================================================
# 9. EXECUTIVE OVERVIEW
# ============================================================

if selected_page == "Executive Overview":

    render_section_title(
        "Executive Overview",
        "Monitor dataset health, analytics activity and operational indicators."
    )

    if df is None:

        st.info(
            "No dataset is currently available. "
            "Visit Data Workspace to upload a dataset."
        )

    else:

        rows = len(df)
        columns = len(df.columns)
        missing = int(df.isnull().sum().sum())
        duplicates = int(df.duplicated().sum())

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            metric_card(
                "TOTAL RECORDS",
                f"{rows:,}",
                "Records in active dataset"
            )

        with col2:
            metric_card(
                "TOTAL VARIABLES",
                columns,
                "Dataset columns"
            )

        with col3:
            metric_card(
                "MISSING VALUES",
                f"{missing:,}",
                "Data completeness check"
            )

        with col4:
            metric_card(
                "DUPLICATE RECORDS",
                f"{duplicates:,}",
                "Duplicate row check"
            )

        st.divider()

        left, right = st.columns([1.5, 1])

        with left:

            st.markdown("### Dataset Profile")

            profile = pd.DataFrame({
                "Column": df.columns.astype(str),
                "Data Type": df.dtypes.astype(str).values,
                "Unique Values": df.nunique().values
            })

            st.dataframe(
                profile,
                use_container_width=True,
                hide_index=True
            )

        with right:

            st.markdown("### Data Completeness")

            complete = (
                100 - (missing / max(rows * columns, 1) * 100)
            )

            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=complete,
                    number={"suffix": "%"},
                    title={"text": "Completeness"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#3B82F6"},
                        "bgcolor": "#17243A",
                        "steps": [
                            {
                                "range": [0, 60],
                                "color": "#3F2630"
                            },
                            {
                                "range": [60, 85],
                                "color": "#443C25"
                            },
                            {
                                "range": [85, 100],
                                "color": "#173B36"
                            }
                        ]
                    }
                )
            )

            fig.update_layout(
                paper_bgcolor="#111B2E",
                font_color="#E5E7EB",
                height=250,
                margin=dict(l=20, r=20, t=45, b=10)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.markdown("### Data Distribution")

        numeric_columns = df.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns:

            selected_column = st.selectbox(
                "Select numeric variable",
                numeric_columns,
                key="overview_numeric"
            )

            fig = px.histogram(
                df,
                x=selected_column,
                marginal="box",
                title=f"Distribution of {selected_column}",
                template="plotly_dark",
                color_discrete_sequence=["#3B82F6"]
            )

            fig.update_layout(
                paper_bgcolor="#0B1120",
                plot_bgcolor="#111B2E"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No numeric columns available for distribution analysis.")


# ============================================================
# 10. DATA WORKSPACE
# ============================================================

elif selected_page == "Data Workspace":

    render_section_title(
        "Data Workspace",
        "Upload, inspect and manage your analytical datasets."
    )

    st.markdown(
        """
        <div class="section-card">
            <h4>Upload a dataset</h4>
            <p>
                Import structured data for validation,
                anomaly detection and business analytics.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Select a file",
        type=["csv", "xlsx", "xls", "json"],
        help="Supported formats: CSV, XLSX, XLS and JSON.",
        key="dataset_upload"
    )

    if uploaded_file is not None:

        if (
            st.session_state.uploaded_filename
            != uploaded_file.name
        ):

            try:

                with st.spinner("Importing dataset..."):

                    new_df = load_uploaded_file(uploaded_file)

                    if new_df.empty:
                        st.error("The uploaded dataset is empty.")

                    else:

                        st.session_state.uploaded_df = new_df.copy()

                        st.session_state.uploaded_filename = (
                            uploaded_file.name
                        )

                        st.session_state.active_source = (
                            "Uploaded Dataset"
                        )

                        st.session_state.validation_result = None
                        st.session_state.anomaly_result = None
                        st.session_state.root_cause_result = None
                        st.session_state.alerts_result = None

                        st.session_state.analysis_timestamp = None

                        st.success(
                            "Dataset imported successfully."
                        )

                        st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to import dataset: {error}"
                )

    if st.session_state.uploaded_df is not None:

        df_upload = st.session_state.uploaded_df

        st.divider()

        st.markdown("### Active Dataset")

        st.success(
            f"Loaded: {st.session_state.uploaded_filename}"
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card(
                "RECORDS",
                f"{len(df_upload):,}"
            )

        with c2:
            metric_card(
                "COLUMNS",
                len(df_upload.columns)
            )

        with c3:
            metric_card(
                "MEMORY",
                f"{df_upload.memory_usage(deep=True).sum() / 1024:.1f} KB"
            )

        st.markdown("### Dataset Preview")
 
        preview_rows = st.slider(
            "Number of records to preview",
            min_value=1,
            max_value=max(1, min(10, len(df_upload))),
            value=max(1, min(5, len(df_upload)))
            )

        st.dataframe(
            df_upload.head(preview_rows),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Dataset Schema")

        st.dataframe(
            pd.DataFrame({
                "Column": df_upload.columns.astype(str),
                "Data Type": df_upload.dtypes.astype(str).values,
                "Non-Null Records": df_upload.count().values,
                "Unique Values": df_upload.nunique().values
            }),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Original Dataset",
            data=df_upload.to_csv(index=False).encode("utf-8"),
            file_name="dashguard_dataset.csv",
            mime="text/csv"
        )

        if st.button(
            "Remove Uploaded Dataset",
            type="secondary"
        ):

            st.session_state.uploaded_df = None
            st.session_state.uploaded_filename = None
            st.session_state.active_source = "Default Dataset"

            st.session_state.validation_result = None
            st.session_state.anomaly_result = None
            st.session_state.root_cause_result = None
            st.session_state.alerts_result = None

            st.rerun()

    else:

        st.info(
            "No uploaded dataset. Select a CSV, Excel or JSON file above."
        )


# ============================================================
# 11. DATA QUALITY
# ============================================================

elif selected_page == "Data Quality":

    render_section_title(
        "Data Quality Intelligence",
        "Evaluate completeness, consistency and reliability of the dataset."
    )

    if df is None:

        st.warning("Upload or select a dataset first.")

    else:

        missing = int(df.isnull().sum().sum())
        duplicates = int(df.duplicated().sum())
        total_cells = max(df.shape[0] * df.shape[1], 1)

        completeness = (
            1 - missing / total_cells
        ) * 100

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card(
                "COMPLETENESS",
                f"{completeness:.2f}%"
            )

        with c2:
            metric_card(
                "MISSING VALUES",
                f"{missing:,}"
            )

        with c3:
            metric_card(
                "DUPLICATES",
                f"{duplicates:,}"
            )

        st.divider()

        st.markdown("### Column-Level Quality Report")

        quality_report = prepare_quality_report(df)

        st.dataframe(
            quality_report,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Missing Value Analysis")

        missing_columns = quality_report[
            quality_report["Missing Values"] > 0
        ]

        if not missing_columns.empty:

            fig = px.bar(
                missing_columns,
                x="Column",
                y="Missing Values",
                title="Missing Values by Column",
                template="plotly_dark",
                color="Missing Values",
                color_continuous_scale="Blues"
            )

            fig.update_layout(
                paper_bgcolor="#0B1120",
                plot_bgcolor="#111B2E"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.success(
                "No missing values detected."
            )

        st.markdown("### Existing Validation Module")

        if st.button(
            "Run Full Data Validation",
            key="run_validation"
        ):

            with st.spinner("Validating dataset..."):

                result = run_module(
                    validate_data,
                    df,
                    "Data Validation"
                )

                st.session_state.validation_result = result

        if st.session_state.validation_result is not None:

            st.markdown("### Validation Results")

            display_result(
                st.session_state.validation_result
            )

        st.download_button(
            "Download Quality Report",
            data=quality_report.to_csv(index=False).encode("utf-8"),
            file_name="dashguard_quality_report.csv",
            mime="text/csv"
        )


# ============================================================
# 12. ANOMALY INTELLIGENCE
# ============================================================

elif selected_page == "Anomaly Intelligence":

    render_section_title(
        "Anomaly Intelligence",
        "Identify unusual patterns and potential deviations in data."
    )

    if df is None:

        st.warning("Upload a dataset first.")

    else:

        numeric_columns = df.select_dtypes(
            include=np.number
        ).columns.tolist()

        st.markdown("### Detection Configuration")

        st.write(
            f"Dataset size: {len(df):,} records"
        )

        st.write(
            f"Numeric variables: {len(numeric_columns)}"
        )

        if st.button(
            "Execute Anomaly Detection",
            key="run_anomaly"
        ):

            with st.spinner(
                "Running existing anomaly detection engine..."
            ):

                result = run_module(
                    detect_anomalies,
                    df,
                    "Anomaly Detection"
                )

                if result is not None:

                    st.session_state.anomaly_result = result

                    st.session_state.analysis_timestamp = (
                        datetime.now().isoformat()
                    )

                    st.success(
                        "Anomaly detection completed."
                    )

        result = st.session_state.anomaly_result

        if result is not None:

            st.divider()

            st.markdown("### Detection Results")

            if isinstance(result, pd.DataFrame):

                st.dataframe(
                    result,
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("### Anomaly Visualization")

                # Identify possible anomaly flag columns.
                flag_columns = [
                    col for col in result.columns
                    if str(col).lower() in [
                        "anomaly",
                        "is_anomaly",
                        "anomaly_flag",
                        "outlier",
                        "is_outlier"
                    ]
                ]

                if flag_columns:

                    flag = flag_columns[0]

                    anomaly_count = int(
                        result[flag].fillna(False).astype(bool).sum()
                    )

                    normal_count = len(result) - anomaly_count

                    c1, c2 = st.columns(2)

                    with c1:
                        metric_card(
                            "ANOMALIES",
                            f"{anomaly_count:,}"
                        )

                    with c2:
                        metric_card(
                            "OTHER RECORDS",
                            f"{normal_count:,}"
                        )

                    fig = px.pie(
                        names=["Anomalies", "Other Records"],
                        values=[anomaly_count, normal_count],
                        title="Detection Distribution",
                        template="plotly_dark",
                        hole=0.55
                    )

                    fig.update_layout(
                        paper_bgcolor="#0B1120"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                elif numeric_columns:

                    available_columns = [
                        c for c in numeric_columns
                        if c in result.columns
                    ]

                    if available_columns:

                        selected_column = st.selectbox(
                            "Select variable for analysis",
                            available_columns,
                            key="anomaly_chart_column"
                        )

                        fig = px.line(
                            result,
                            y=selected_column,
                            title=f"{selected_column} Pattern",
                            template="plotly_dark"
                        )

                        fig.update_layout(
                            paper_bgcolor="#0B1120",
                            plot_bgcolor="#111B2E"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                st.download_button(
                    "Download Anomaly Results",
                    data=result.to_csv(index=False).encode("utf-8"),
                    file_name="dashguard_anomalies.csv",
                    mime="text/csv"
                )

            else:

                display_result(result)


# ============================================================
# 13. ROOT CAUSE ANALYSIS
# ============================================================

elif selected_page == "Root Cause Analysis":

    render_section_title(
        "Root Cause Intelligence",
        "Investigate detected anomalies and identify possible contributing factors."
    )

    if df is None:

        st.warning("Upload a dataset first.")

    else:

        st.info(
            "Run anomaly detection first for a more useful investigation. "
            "The existing root cause module is called with the active dataset."
        )

        if st.button(
            "Start Root Cause Analysis",
            key="run_root_cause"
        ):

            with st.spinner(
                "Analyzing possible root causes..."
            ):

                result = run_module(
                    analyze_root_cause,
                    df,
                    "Root Cause Analysis"
                )

                st.session_state.root_cause_result = result

                if result is not None:

                    st.success(
                        "Root cause analysis completed."
                    )

        if st.session_state.root_cause_result is not None:

            st.markdown("### Investigation Results")

            display_result(
                st.session_state.root_cause_result
            )


# ============================================================
# 14. ALERT CENTER
# ============================================================

elif selected_page == "Alert Center":

    render_section_title(
        "Alert Center",
        "Review and generate alerts from the active dataset."
    )

    if df is None:

        st.warning("Upload a dataset first.")

    else:

        if st.button(
            "Generate New Alerts",
            key="generate_alerts"
        ):

            with st.spinner("Generating alerts..."):

                alerts = run_module(
                    generate_alerts,
                    df,
                    "Alert Generation"
                )

                if alerts is not None:

                    st.session_state.alerts_result = alerts

                    if save_alerts is not None:

                        try:

                            save_alerts(alerts)

                        except Exception as error:

                            st.warning(
                                f"Alert saving failed: {error}"
                            )

                    st.success(
                        "Alert generation completed."
                    )

        alerts = st.session_state.alerts_result

        if alerts is not None:

            st.markdown("### Latest Alerts")

            if isinstance(alerts, pd.DataFrame):

                st.dataframe(
                    alerts,
                    use_container_width=True,
                    hide_index=True
                )

            elif isinstance(alerts, list):

                for index, alert in enumerate(alerts):

                    st.markdown(
                        f"""
                        <div class="section-card">
                            <b>Alert {index + 1}</b><br>
                            {str(alert)}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:

                display_result(alerts)

            st.download_button(
                "Download Alerts",
                data=prepare_json_download(alerts),
                file_name="dashguard_alerts.json",
                mime="application/json"
            )

        else:

            st.info(
                "No alerts generated yet. Select Generate New Alerts."
            )


# ============================================================
# 15. AI DATA ASSISTANT
# ============================================================

elif selected_page == "AI Data Assistant":

    render_section_title(
        "AI Data Assistant",
        "Ask questions about your active dataset using natural-language analysis."
    )

    if df is None:

        st.warning("Upload a dataset before using the assistant.")

    else:

        st.markdown(
            """
            <div class="section-card">
                <h4>Data Intelligence Assistant</h4>
                <p>
                    Ask questions about dataset statistics,
                    missing values, trends and unusual patterns.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("### Dataset Context")

        st.write(
            f"Analyzing {len(df):,} records "
            f"and {len(df.columns)} columns."
        )

        question = st.text_area(
            "Ask a question about your data",
            placeholder=(
                "Example: Which column has the most missing values?\n"
                "Example: What is the average sales value?"
            ),
            height=100,
            key="assistant_question"
        )

        def answer_data_question(question, data):

            q = question.lower().strip()

            if not q:
                return "Please enter a question."

            numeric = data.select_dtypes(
                include=np.number
            )

            if any(word in q for word in [
                "missing", "null", "empty", "incomplete"
            ]):

                missing = data.isnull().sum()

                if missing.sum() == 0:
                    return "There are no missing values in this dataset."

                return (
                    "Missing value analysis:\n\n"
                    + missing[missing > 0].to_string()
                )

            if any(word in q for word in [
                "duplicate", "duplicated"
            ]):

                return (
                    f"Total duplicate records: "
                    f"{data.duplicated().sum()}"
                )

            if any(word in q for word in [
                "average", "mean"
            ]):

                if numeric.empty:
                    return "No numeric columns are available."

                return (
                    "Average values by numeric column:\n\n"
                    + numeric.mean().to_string()
                )

            if any(word in q for word in [
                "maximum", "highest", "largest", "top"
            ]):

                if numeric.empty:
                    return "No numeric columns are available."

                return (
                    "Maximum values:\n\n"
                    + numeric.max().to_string()
                )

            if any(word in q for word in [
                "minimum", "lowest", "smallest"
            ]):

                if numeric.empty:
                    return "No numeric columns are available."

                return (
                    "Minimum values:\n\n"
                    + numeric.min().to_string()
                )

            if any(word in q for word in [
                "correlation", "relationship"
            ]):

                if len(numeric.columns) < 2:
                    return "At least two numeric columns are required."

                return (
                    "Correlation matrix:\n\n"
                    + numeric.corr().round(3).to_string()
                )

            if any(word in q for word in [
                "summary", "describe", "statistics"
            ]):

                return (
                    "Dataset statistical summary:\n\n"
                    + data.describe(include="all").to_string()
                )

            if any(word in q for word in [
                "columns", "fields", "variables"
            ]):

                return (
                    "Dataset columns:\n\n"
                    + ", ".join(map(str, data.columns))
                )

            if any(word in q for word in [
                "rows", "records", "size"
            ]):

                return (
                    f"Dataset contains {len(data):,} records "
                    f"and {len(data.columns)} columns."
                )

            return (
                "I can currently answer questions about:\n"
                "- Missing values\n"
                "- Duplicate records\n"
                "- Average and maximum values\n"
                "- Minimum values\n"
                "- Correlations\n"
                "- Statistical summaries\n"
                "- Dataset columns and size\n\n"
                "For open-ended questions and AI-generated "
                "business insights, connect an LLM provider."
            )

        if st.button(
            "Analyze Question",
            key="ask_assistant"
        ):

           ''' answer = answer_data_question(
                question,
                df,
                webhook_url=st.secrets.get("https://komala28.app.n8n.cloud/webhook/dashguard-agent"),
                api_key=st.secrets.get("N8N_API_KEY")
            )'''
            answer = analyze_question(
                df,
                question,
                webhook_url=st.secrets.get("N8N_WEBHOOK_URL"),
                api_key=st.secrets.get("N8N_API_KEY")
            )
            
            st.session_state.assistant_history.append({
                "question": question,
                "answer": answer,
                "time": datetime.now().strftime("%H:%M:%S")
            })

        st.divider()

        st.markdown("### Conversation")

        for item in reversed(
            st.session_state.assistant_history
        ):

            with st.chat_message("user"):

                st.write(item["question"])

            with st.chat_message("assistant"):

                st.write(item["answer"])

        if st.button(
            "Clear Conversation",
            key="clear_assistant"
        ):

            st.session_state.assistant_history = []

            st.rerun()


# ============================================================
# 16. REPORTS AND EXPORTS
# ============================================================

elif selected_page == "Reports & Exports":

    render_section_title(
        "Reports & Exports",
        "Export dataset information and available analysis results."
    )

    if df is None:

        st.warning("Upload or select a dataset first.")

    else:

        st.markdown("### Available Exports")

        st.write(
            "Generate and download reports for your active dataset."
        )

        quality_report = prepare_quality_report(df)

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "Download Dataset CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="dashguard_dataset.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:

            st.download_button(
                "Download Quality Report",
                data=quality_report.to_csv(index=False).encode("utf-8"),
                file_name="dashguard_quality_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        anomaly_result = st.session_state.anomaly_result

        if isinstance(anomaly_result, pd.DataFrame):

            st.download_button(
                "Download Anomaly Report",
                data=anomaly_result.to_csv(index=False).encode("utf-8"),
                file_name="dashguard_anomaly_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        if st.session_state.alerts_result is not None:

            st.download_button(
                "Download Alert Report",
                data=prepare_json_download(
                    st.session_state.alerts_result
                ),
                file_name="dashguard_alert_report.json",
                mime="application/json",
                use_container_width=True
            )

        st.divider()

        st.markdown("### Dataset Summary")

        summary = {
            "application": APP_NAME,
            "version": APP_VERSION,
            "generated_at": datetime.now().isoformat(),
            "dataset_name": (
                st.session_state.uploaded_filename
                if st.session_state.active_source == "Uploaded Dataset"
                else "Default Dataset"
            ),
            "total_records": len(df),
            "total_columns": len(df.columns),
            "missing_values": int(df.isnull().sum().sum()),
            "duplicate_records": int(df.duplicated().sum()),
            "columns": list(map(str, df.columns))
        }

        st.json(summary)

        st.download_button(
            "Download Executive Summary JSON",
            data=prepare_json_download(summary),
            file_name="dashguard_executive_summary.json",
            mime="application/json"
        )


# ============================================================
# 17. FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        <strong style="color:#94A3B8;">
            🛡️ DASHGUARD AI
        </strong>
        <br>
        Intelligent Data Monitoring & Enterprise Analytics
        <br>
        Python · Streamlit · Pandas · Plotly
        <br><br>
        © 2026 DashGuard AI | Version 2.0
    </div>
    """,
    unsafe_allow_html=True
)
