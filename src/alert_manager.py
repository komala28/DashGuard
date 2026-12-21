
import os
import urllib.request
import urllib.error
import json
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ALERT_FOLDER = PROJECT_ROOT / "reports"


def generate_alerts(freshness, issues, anomalies):

    alerts = []

    # Check data freshness
    if freshness["status"] != "FRESH":
        alerts.append({
            "severity": "HIGH",
            "category": "Data Freshness",
            "message": freshness["message"]
        })

    # Check validation findings
    for issue in issues:
        alerts.append({
            "severity": "MEDIUM",
            "category": "Data Quality",
            "message": issue
        })

    # Check price anomalies
    for anomaly in anomalies:
        alerts.append({
            "severity": "HIGH",
            "category": "Price Anomaly",
            "message": (
                f"{anomaly['Region']} region, "
                f"{anomaly['Plan']} plan has a "
                f"{anomaly['Deviation percentage']}% "
                f"price deviation."
            ),
            "details": anomaly
        })

    return alerts


def save_alerts(alerts):

    ALERT_FOLDER.mkdir(parents=True, exist_ok=True)

    alert_file = ALERT_FOLDER / "dashguard_alerts.json"

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_alerts": len(alerts),
        "alerts": alerts
    }

    with open(alert_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    return alert_file


def send_teams_alert(alerts):

    webhook_url = os.getenv("DASHGUARD_TEAMS_WEBHOOK")

    if not webhook_url:
        return "Teams webhook not configured. Local alerts were saved."

    if not alerts:
        return "No alerts to send."

    message = "🛡️ DASHGUARD AI ALERTS\n\n"

    for alert in alerts:
        message += (
            f"[{alert['severity']}] "
            f"{alert['category']}\n"
            f"{alert['message']}\n\n"
        )

    payload = {
        "text": message
    }

    request = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            if 200 <= response.status < 300:
                return "Teams notification sent successfully."

            return f"Teams returned status: {response.status}"

    except urllib.error.HTTPError as error:
        return f"Teams HTTP error: {error.code}"

    except Exception as error:
        return f"Teams notification failed: {error}"



if __name__ == "__main__":
    print("Alert manager is ready.")
