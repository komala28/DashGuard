
from alert_manager import generate_alerts, save_alerts
from tableau_simulator import simulate_tableau_refresh
from freshness_monitor import check_data_freshness
from data_validator import validate_data
from anomaly_detector import detect_anomalies
from root_cause import analyze_root_cause
from ai_explainer import explain_findings
from report_generator import generate_report


def run_dashguard():

    print("\n" + "=" * 50)
    print("             DASHGUARD AI AGENT")
    print("=" * 50)

    try:
        # STEP 1: Retrieve refreshed data
        print("\n[1/7] Retrieving dashboard data...")

        data, refresh_status = simulate_tableau_refresh()

        print("Data source:", refresh_status["source"])
        print("Records retrieved:", len(data))

        # STEP 2: Check data freshness
        print("\n[2/7] Checking data freshness...")

        freshness = check_data_freshness()

        print("Freshness status:", freshness["status"])
        print("Message:", freshness["message"])

        # STEP 3: Validate data
        print("\n[3/7] Validating data...")

        issues = validate_data(data)

        if freshness["status"] != "FRESH":
            issues.append(
                "Data freshness warning: " + freshness["message"]
            )

        if issues:
            for issue in issues:
                print("WARNING:", issue)
        else:
            print("No validation warnings found.")

        # STEP 4: Detect anomalies
        print("\n[4/7] Detecting price anomalies...")

        anomalies = detect_anomalies(data)

        print("Anomalies detected:", len(anomalies))

        for anomaly in anomalies:
            print(anomaly)

        # STEP 5: Root-cause analysis
        print("\n[5/7] Performing root-cause analysis...")

        analysis = analyze_root_cause(data)

        for dimension, records in analysis.items():
            print(f"\n{dimension}:")

            for record in records:
                print(record)

        # STEP 6: AI explanation
        print("\n[6/7] Generating AI explanation...")

        explanation = explain_findings(
            issues,
            anomalies,
            analysis
        )

        print("\nDASHGUARD AI FINDINGS")
        print("---------------------")
        print(explanation)

        # STEP 7: Generate report
        # GENERATE AUTOMATIC ALERTS
        
        # GENERATE AUTOMATIC ALERTS
        from alert_manager import (
            generate_alerts,
            save_alerts,
            send_teams_alert
            )
        alert_path = save_alerts(alerts)
        teams_result = send_teams_alert(alerts)
        print("\nMICROSOFT TEAMS")
        print(teams_result)
        print("\nGenerating automatic alerts...")
        alerts = generate_alerts(
             freshness,
             issues,
             anomalies
             )

        alert_path = save_alerts(alerts)

        print("Total alerts generated:", len(alerts))

        for alert in alerts:
             print(
                  f"[{alert['severity']}] "
                  f"{alert['category']}: "
                  f"{alert['message']}"
                  )

        print("Alerts saved:", alert_path)
        print("\n[7/7] Generating final report...")

        report_path = generate_report(
            data,
            issues,
            anomalies,
            analysis,
            explanation
        )

        print("\nReport saved:")
        print(report_path)

        print("\n" + "=" * 50)
        print("       DASHGUARD EXECUTION COMPLETE")
        print("=" * 50)

    except Exception as error:
        print("\nDASHGUARD EXECUTION FAILED")
        print("Error:", error)


if __name__ == "__main__":
    run_dashguard()
