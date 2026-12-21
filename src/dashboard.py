
import json
from alert_manager import generate_alerts, save_alerts
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from data_fetcher import load_data
from data_validator import validate_data
from anomaly_detector import detect_anomalies
from root_cause import analyze_root_cause
from ai_explainer import explain_findings

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="DashGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #101827;
    color: #E5E7EB;
}

/* Headings */
h1, h2, h3 {
    color: #E5E7EB !important;
}

/* Paragraphs */
p, label, span {
    color: #CBD5E1;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #172338;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

/* Buttons */
.stButton > button {
    background-color: #3B82F6;
    color: white;
    border-radius: 8px;
    border: none;
}

/* Buttons hover */
.stButton > button:hover {
    background-color: #2563EB;
    color: white;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------

st.sidebar.title("🛡️ DashGuard AI")
st.sidebar.caption("Intelligent Data Monitoring")
st.sidebar.divider()


page = st.sidebar.radio(
    "Navigation",
    ["Overview", "Data Analysis", "AI Insights", "Alert History"]
)
st.sidebar.divider()
st.sidebar.caption("Version 1.0 | Local AI")

# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">DashGuard Monitoring Center</div>',
    unsafe_allow_html=True
)
st.caption("Automated price realization monitoring and anomaly investigation")

# ---------------- RUN ANALYSIS ----------------

if st.button("▶ Run DashGuard Analysis", type="primary"):
    with st.spinner("DashGuard is analyzing your dataset..."):
        try:
            data = load_data()
            issues = validate_data(data)
            anomalies = detect_anomalies(data)
            analysis = analyze_root_cause(data)
            explanation = explain_findings(
                issues, anomalies, analysis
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

# ---------------- DISPLAY RESULTS ----------------

if "results" not in st.session_state:
    st.info("Run DashGuard Analysis to view monitoring results.")

else:
    results = st.session_state["results"]

    data = results["data"]
    issues = results["issues"]
    anomalies = results["anomalies"]
    analysis = results["analysis"]

    # -------- OVERVIEW PAGE --------

    if page == "Overview":

        st.subheader("System Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Records", len(data))
        c2.metric("Validation Warnings", len(issues))
        c3.metric("Detected Anomalies", len(anomalies))

        status = "Attention Required" if issues or anomalies else "Healthy"
        c4.metric("System Status", status)

        st.divider()

        st.subheader("Dataset Preview")
        st.dataframe(data, use_container_width=True)

        st.subheader("Anomaly Alerts")

        if anomalies:
            for item in anomalies:
                st.error(
                    f"{item['Region']} | {item['Plan']} | "
                    f"{item['Deviation percentage']}% deviation"
                )
        else:
            st.success("No anomalies detected.")

        st.subheader("Validation Findings")

        if issues:
            for issue in issues:
                st.warning(issue)
        else:
            st.success("No validation warnings.")

    # -------- DATA ANALYSIS PAGE --------

    elif page == "Data Analysis":

        st.subheader("Price Analysis")

        chart_data = data.copy()

        chart_data["Expected price"] = pd.to_numeric(
            chart_data["Expected price"], errors="coerce"
        )
        chart_data["Actual price"] = pd.to_numeric(
            chart_data["Actual price"], errors="coerce"
        )

        valid_data = chart_data.dropna(
            subset=["Expected price", "Actual price"]
        )

        if not valid_data.empty:

            st.markdown("### Expected vs Actual Price")

            fig = px.bar(
                valid_data,
                x="Region",
                y=["Expected price", "Actual price"],
                barmode="group",
                title="Price Comparison by Region"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Price Difference by Plan")

            plan_data = (
                valid_data.assign(
                    Difference=lambda x:
                    x["Expected price"] - x["Actual price"]
                )
                .groupby("Plan", as_index=False)["Difference"]
                .sum()
            )

            fig2 = px.bar(
                plan_data,
                x="Plan",
                y="Difference",
                title="Total Price Difference by Plan"
            )

            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Root-Cause Breakdown")

        for dimension, records in analysis.items():
            with st.expander(f"{dimension} Analysis"):
                st.dataframe(
                    pd.DataFrame(records),
                    use_container_width=True
                )

    # -------- AI INSIGHTS PAGE --------

    elif page == "AI Insights":

        st.subheader("AI-Generated Insights")

        st.markdown(results["explanation"])

        st.divider()

        st.subheader("Detected Anomaly Details")

        if anomalies:
            st.dataframe(
                pd.DataFrame(anomalies),
                use_container_width=True
            )
        else:
            st.success("No anomalies found.")

        st.subheader("Download Analysis Report")

        report = {
            "total_records": len(data),
            "validation_findings": issues,
            "anomalies": anomalies,
            "root_cause_analysis": analysis,
            "ai_explanation": results["explanation"]
        }

        import json

        st.download_button(
            label="Download JSON Report",
            data=json.dumps(report, indent=4, default=str),
            file_name="dashguard_report.json",
            mime="application/json"
        )


            # -------- ALERT HISTORY PAGE --------

    elif page == "Alert History":

        st.subheader("DashGuard Alert Center")

        alert_file = PROJECT_ROOT / "reports" / "dashguard_alerts.json"

        if alert_file.exists():

            with open(alert_file, "r", encoding="utf-8") as file:
                alert_data = json.load(file)

            st.metric(
                "Total Alerts",
                alert_data.get("total_alerts", 0)
            )

            st.caption(
                "Generated at: " +
                alert_data.get("generated_at", "Unknown")
            )

            alerts = alert_data.get("alerts", [])

            if alerts:
                for alert in alerts:

                    severity = alert.get("severity", "INFO")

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
            st.info("No alert history available. Run an analysis first.")