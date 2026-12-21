
import json
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_FOLDER = PROJECT_ROOT / "reports"


def generate_report(
    data,
    issues,
    anomalies,
    analysis,
    explanation
):
    REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

    report = {
        "project": "DashGuard",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_records": int(len(data)),

        "validation_status": (
            "Warnings found" if issues else "Passed"
        ),

        "validation_findings": issues,

        "anomaly_count": len(anomalies),

        "anomalies": anomalies,

        "root_cause_analysis": analysis,

        "ai_explanation": explanation
    }

    report_path = REPORT_FOLDER / "dashguard_report.json"

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    return report_path


if __name__ == "__main__":
    print(
        "This module is called by agent.py "
        "to generate the complete report."
    )
