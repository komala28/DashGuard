
import json
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PROJECT PATH ----------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_PATH = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_PATH))

# ---------------- PROJECT MODULES ----------------

from alert_manager import generate_alerts, save_alerts
from data_fetcher import load_data
from data_validator import validate_data
from anomaly_detector import detect_anomalies
from root_cause import analyze_root_cause
from ai_explainer import explain_findings


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="DashGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# DASHGUARD MODERN THEME SYSTEM
# ==========================================

def apply_dashboard_theme():

    theme = st.sidebar.radio(
        "🎨 Appearance",
        ["Dark", "Light"],
        horizontal=True,
        key="dashguard_theme"
    )

    if theme == "Dark":

        colors = {
            "bg": "#0B1120",
            "sidebar": "#111B2E",
            "card": "#172338",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "border": "#29384F",
            "primary": "#6366F1",
            "hover": "#818CF8",
            "input": "#172338",
            "shadow": "rgba(0,0,0,0.20)",
            "success": "#10B981",
            "danger": "#EF4444",
            "warning": "#F59E0B"
        }

    else:

        colors = {
            "bg": "#F4F7FB",
            "sidebar": "#FFFFFF",
            "card": "#FFFFFF",
            "text": "#172033",
            "muted": "#64748B",
            "border": "#E2E8F0",
            "primary": "#4F46E5",
            "hover": "#4338CA",
            "input": "#FFFFFF",
            "shadow": "rgba(15,23,42,0.05)",
            "success": "#059669",
            "danger": "#DC2626",
            "warning": "#D97706"
        }

    css = """
    <style>

    /* GLOBAL APPLICATION */

    .stApp {
        background: __BG__;
        color: __TEXT__;
    }

    .main .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* HEADINGS */

    h1, h2, h3, h4 {
        color: __TEXT__ !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }

    p, label {
        color: __TEXT__;
    }

    /* MAIN TITLE */

    .main-title {
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -1px;
        color: __TEXT__;
        margin-bottom: 8px;
    }

    .subtitle {
        color: __MUTED__;
        font-size: 15px;
        margin-bottom: 25px;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: __SIDEBAR__;
        border-right: 1px solid __BORDER__;
    }

    [data-testid="stSidebar"] > div {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: __TEXT__ !important;
    }

    /* METRIC CARDS */

    [data-testid="stMetric"] {
        background: __CARD__;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid __BORDER__;
        box-shadow: 0 4px 16px __SHADOW__;
        transition: all 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: __PRIMARY__;
        transform: translateY(-2px);
    }

    [data-testid="stMetricLabel"] {
        color: __MUTED__ !important;
    }

    [data-testid="stMetricValue"] {
        color: __TEXT__ !important;
        font-weight: 750;
    }

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button {
        background: __PRIMARY__;
        color: #FFFFFF !important;
        border: 1px solid __PRIMARY__;
        border-radius: 9px;
        padding: 0.55rem 1.2rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: __HOVER__;
        border-color: __HOVER__;
        transform: translateY(-1px);
    }

    /* INPUT FIELDS */

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background: __INPUT__ !important;
        color: __TEXT__ !important;
        border-radius: 8px;
        border-color: __BORDER__;
    }

    [data-baseweb="select"] > div {
        background: __INPUT__;
        border-color: __BORDER__;
        color: __TEXT__;
    }

    /* RADIO AND CHECKBOX */

    .stRadio label,
    .stCheckbox label {
        color: __TEXT__ !important;
    }

    /* TABS */

    .stTabs [data-baseweb="tab"] {
        color: __MUTED__;
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        color: __PRIMARY__ !important;
    }

    /* EXPANDERS */

    [data-testid="stExpander"] {
        background: __CARD__;
        border: 1px solid __BORDER__;
        border-radius: 12px;
    }

    /* DATA TABLES */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid __BORDER__;
        border-radius: 12px;
        overflow: hidden;
    }

    /* FILE UPLOADER */

    [data-testid="stFileUploader"] {
        background: __CARD__;
        border: 1px dashed __PRIMARY__;
        border-radius: 12px;
        padding: 12px;
    }

    /* ALERTS */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* CHART CONTAINERS */

    [data-testid="stPlotlyChart"] {
        background: __CARD__;
        border: 1px solid __BORDER__;
        border-radius: 12px;
        padding: 8px;
    }

    /* DIVIDERS */

    hr {
        border-color: __BORDER__ !important;
    }

    /* LINKS */

    a {
        color: __PRIMARY__ !important;
    }

    /* FOOTER */

    footer {
        visibility: hidden;
    }

    </style>
    """

    replacements = {
        "__BG__": colors["bg"],
        "__SIDEBAR__": colors["sidebar"],
        "__CARD__": colors["card"],
        "__TEXT__": colors["text"],
        "__MUTED__": colors["muted"],
        "__BORDER__": colors["border"],
        "__PRIMARY__": colors["primary"],
        "__HOVER__": colors["hover"],
        "__INPUT__": colors["input"],
        "__SHADOW__": colors["shadow"]
    }

    for key, value in replacements.items():
        css = css.replace(key, value)

    st.markdown(css, unsafe_allow_html=True)

    return theme, colors


# ---------------- APPLY THEME ----------------

theme, colors = apply_dashboard_theme()


# ==========================================
# PLOTLY CHART THEME
# ==========================================

def style_chart(fig):

    chart_template = (
        "plotly_dark" if theme == "Dark"
        else "plotly_white"
    )

    fig.update_layout(
        template=chart_template,

        paper_bgcolor=colors["card"],
        plot_bgcolor=colors["card"],

        font=dict(
            color=colors["text"],
            family="Arial"
        ),

        title_font=dict(
            size=18,
            color=colors["text"]
        ),

        margin=dict(
            l=30,
            r=30,
            t=55,
            b=30
        ),

        legend=dict(
            font=dict(color=colors["text"])
        )
    )

    fig.update_xaxes(
        gridcolor=colors["border"],
        zerolinecolor=colors["border"]
    )

    fig.update_yaxes(
        gridcolor=colors["border"],
        zerolinecolor=colors["border"]
    )

    return fig


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    """
    <h1 style="font-size:27px;">
        🛡️ DashGuard AI
    </h1>
    <p style="color:#94A3B8;">
        Intelligent Data Monitoring
    </p>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Data Analysis",
        "AI Insights",
        "Alert History"
    ],
    key="navigation"
)

st.sidebar.divider()

st.sidebar.caption("Version 1.0 | Local AI")
st.sidebar.caption("Powered by DashGuard")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    '<div class="main-title">DashGuard Monitoring Center</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Automated price realization monitoring and anomaly investigation'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# RUN ANALYSIS
# ==========================================

if st.button(
    "▶ Run DashGuard Analysis",
    type="primary",
    use_container_width=False
):

    with st.spinner("DashGuard is analyzing your dataset..."):

        try:

            data = load_data()

            issues = validate_data(data)

            anomalies = detect_anomalies(data)

            analysis = analyze_root_cause(data)

            explanation = explain_findings(
                issues,
                anomalies,
                analysis
            )

            alerts = generate_alerts(
                {
                    "status": "FRESH",
                    "message": "Dashboard data is up to date."
                },
                issues,
                anomalies
            )

            save_alerts(alerts)

            st.session_state["results"] = {
                "data": data,
                "issues": issues,
                "anomalies": anomalies,
                "analysis": analysis,
                "explanation": explanation
            }

            st.success("Analysis completed successfully!")

        except Exception as error:

            st.error(f"Analysis failed: {error}")


# ==========================================
# DISPLAY RESULTS
# ==========================================

if "results" not in st.session_state:

    st.info(
        "Run DashGuard Analysis to view monitoring results."
    )

else:

    results = st.session_state["results"]

    data = results["data"]
    issues = results["issues"]
    anomalies = results["anomalies"]
    analysis = results["analysis"]


    # ======================================
    # OVERVIEW PAGE
    # ======================================

    if page == "Overview":

        st.subheader("📊 System Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Records",
            len(data)
        )

        c2.metric(
            "Validation Warnings",
            len(issues)
        )

        c3.metric(
            "Detected Anomalies",
            len(anomalies)
        )

        status = (
            "Attention Required"
            if issues or anomalies
            else "Healthy"
        )

        c4.metric(
            "System Status",
            status
        )

        st.divider()

        # Dataset Preview

        st.subheader("📁 Dataset Preview")

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )

        # Anomaly Alerts

        st.subheader("🚨 Anomaly Alerts")

        if anomalies:

            for item in anomalies:

                st.error(
                    f"{item['Region']} | "
                    f"{item['Plan']} | "
                    f"{item['Deviation percentage']}% deviation"
                )

        else:

            st.success("No anomalies detected.")

        # Validation Findings

        st.subheader("🔍 Validation Findings")

        if issues:

            for issue in issues:
                st.warning(issue)

        else:

            st.success("No validation warnings.")


    # ======================================
    # DATA ANALYSIS PAGE
    # ======================================

    elif page == "Data Analysis":

        st.subheader("📈 Price Analysis")

        chart_data = data.copy()

        chart_data["Expected price"] = pd.to_numeric(
            chart_data["Expected price"],
            errors="coerce"
        )

        chart_data["Actual price"] = pd.to_numeric(
            chart_data["Actual price"],
            errors="coerce"
        )

        valid_data = chart_data.dropna(
            subset=[
                "Expected price",
                "Actual price"
            ]
        )

        if not valid_data.empty:

            # Expected vs Actual Price

            st.markdown("### Expected vs Actual Price")

            fig = px.bar(
                valid_data,
                x="Region",
                y=[
                    "Expected price",
                    "Actual price"
                ],
                barmode="group",
                title="Price Comparison by Region",
                color_discrete_sequence=[
                    colors["primary"],
                    colors["success"]
                ]
            )

            fig = style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Price Difference by Plan

            st.markdown("### Price Difference by Plan")

            plan_data = (
                valid_data.assign(
                    Difference=lambda x:
                    x["Expected price"] - x["Actual price"]
                )
                .groupby(
                    "Plan",
                    as_index=False
                )["Difference"]
                .sum()
            )

            fig2 = px.bar(
                plan_data,
                x="Plan",
                y="Difference",
                title="Total Price Difference by Plan",
                color="Difference",
                color_continuous_scale=[
                    "#10B981",
                    "#6366F1",
                    "#EF4444"
                ]
            )

            fig2 = style_chart(fig2)

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        else:

            st.warning(
                "No valid price records available for analysis."
            )

        # Root Cause Breakdown

        st.markdown("### Root-Cause Breakdown")

        for dimension, records in analysis.items():

            with st.expander(
                f"🔎 {dimension} Analysis"
            ):

                st.dataframe(
                    pd.DataFrame(records),
                    use_container_width=True
                )


    # ======================================
    # AI INSIGHTS PAGE
    # ======================================

    elif page == "AI Insights":

        st.subheader("🤖 AI-Generated Insights")

        st.markdown(results["explanation"])

        st.divider()

        st.subheader("🚨 Detected Anomaly Details")

        if anomalies:

            st.dataframe(
                pd.DataFrame(anomalies),
                use_container_width=True
            )

        else:

            st.success("No anomalies found.")

        # Download Report

        st.subheader("📥 Download Analysis Report")

        report = {
            "total_records": len(data),
            "validation_findings": issues,
            "anomalies": anomalies,
            "root_cause_analysis": analysis,
            "ai_explanation": results["explanation"]
        }

        st.download_button(
            label="Download JSON Report",
            data=json.dumps(
                report,
                indent=4,
                default=str
            ),
            file_name="dashguard_report.json",
            mime="application/json"
        )


    # ======================================
    # ALERT HISTORY PAGE
    # ======================================

    elif page == "Alert History":

        st.subheader("🔔 DashGuard Alert Center")

        alert_file = (
            PROJECT_ROOT
            / "reports"
            / "dashguard_alerts.json"
        )

        if alert_file.exists():

            with open(
                alert_file,
                "r",
                encoding="utf-8"
            ) as file:

                alert_data = json.load(file)

            st.metric(
                "Total Alerts",
                alert_data.get("total_alerts", 0)
            )

            st.caption(
                "Generated at: "
                + alert_data.get(
                    "generated_at",
                    "Unknown"
                )
            )

            alerts = alert_data.get("alerts", [])

            if alerts:

                for alert in alerts:

                    severity = alert.get(
                        "severity",
                        "INFO"
                    )

                    if severity == "HIGH":

                        st.error(
                            f"🚨 {severity} | "
                            f"{alert.get('category')}\n\n"
                            f"{alert.get('message')}"
                        )

                    else:

                        st.warning(
                            f"⚠️ {severity} | "
                            f"{alert.get('category')}\n\n"
                            f"{alert.get('message')}"
                        )

            else:

                st.success("No alerts found.")

        else:

            st.info(
                "No alert history available. "
                "Run an analysis first."
            )
