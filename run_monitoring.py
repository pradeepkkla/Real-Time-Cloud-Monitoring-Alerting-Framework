"""Batch monitoring job: evaluates metrics, writes alerts, summary, incidents, and logs."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

try:
    from src.alert_engine import THRESHOLDS, evaluate_alerts, service_status
except ModuleNotFoundError:  # Allows running from src/ directly.
    from alert_engine import THRESHOLDS, evaluate_alerts, service_status

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "cloud_metrics_sample.csv"
OUTPUT_DIR = ROOT / "outputs"
LOG_DIR = ROOT / "logs"
ALERTS_PATH = OUTPUT_DIR / "alerts.csv"
SUMMARY_PATH = OUTPUT_DIR / "health_summary.csv"
INCIDENT_PATH = OUTPUT_DIR / "incident_report.json"
LOG_PATH = LOG_DIR / "monitoring.log"


def configure_logging() -> logging.Logger:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("cloud-monitoring")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    file_handler = logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8")
    formatter = logging.Formatter("%(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def write_json_log(logger: logging.Logger, record: dict) -> None:
    logger.info(json.dumps(record, default=str))


def create_health_summary(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby("service", as_index=False).agg(
        avg_cpu=("cpu_usage", "mean"),
        max_cpu=("cpu_usage", "max"),
        avg_memory=("memory_usage", "mean"),
        max_memory=("memory_usage", "max"),
        avg_latency_ms=("latency_ms", "mean"),
        p95_latency_ms=("latency_ms", lambda x: x.quantile(0.95)),
        avg_error_rate=("error_rate", "mean"),
        max_error_rate=("error_rate", "max"),
        total_requests=("requests_per_min", "sum"),
    )
    return grouped.round(2)


def create_incident_report(alerts_df: pd.DataFrame) -> dict:
    if alerts_df.empty:
        return {
            "total_alerts": 0,
            "critical_alerts": 0,
            "warning_alerts": 0,
            "most_affected_service": None,
            "top_trigger_metric": None,
            "recommendation": "No incident detected in the evaluated window.",
        }

    service_counts = alerts_df["service"].value_counts()
    metric_counts = alerts_df["metric"].value_counts()
    critical_alerts = int((alerts_df["severity"] == "CRITICAL").sum())
    warning_alerts = int((alerts_df["severity"] == "WARNING").sum())

    return {
        "total_alerts": int(len(alerts_df)),
        "critical_alerts": critical_alerts,
        "warning_alerts": warning_alerts,
        "most_affected_service": service_counts.index[0],
        "most_affected_service_alert_count": int(service_counts.iloc[0]),
        "top_trigger_metric": metric_counts.index[0],
        "top_trigger_metric_alert_count": int(metric_counts.iloc[0]),
        "severity_distribution": alerts_df["severity"].value_counts().to_dict(),
        "recommendation": "Prioritise critical alerts first, validate recent deployments, and inspect service-specific logs for the most affected service.",
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = configure_logging()

    if not DATA_PATH.exists():
        raise FileNotFoundError("Run `python src/generate_dataset.py` before monitoring.")

    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    rows = df.to_dict(orient="records")

    all_alerts = []
    status_records = []

    for row in rows:
        status = service_status(row)
        status_records.append(status)
        log_record = {
            "timestamp": str(row["timestamp"]),
            "service": row["service"],
            "level": "INFO" if status == "healthy" else status.upper(),
            "status": status,
            "cpu_usage": row["cpu_usage"],
            "memory_usage": row["memory_usage"],
            "disk_usage": row["disk_usage"],
            "latency_ms": row["latency_ms"],
            "error_rate": row["error_rate"],
            "message": f"Service health evaluated as {status}",
        }
        write_json_log(logger, log_record)
        all_alerts.extend(evaluate_alerts(row))

    df["computed_status"] = status_records
    alerts_df = pd.DataFrame(all_alerts)
    alerts_df.to_csv(ALERTS_PATH, index=False)

    summary_df = create_health_summary(df)
    summary_df.to_csv(SUMMARY_PATH, index=False)

    incident_report = create_incident_report(alerts_df)
    INCIDENT_PATH.write_text(json.dumps(incident_report, indent=2), encoding="utf-8")

    print(f"Alerts written: {ALERTS_PATH}")
    print(f"Health summary written: {SUMMARY_PATH}")
    print(f"Incident report written: {INCIDENT_PATH}")
    print(f"Structured log written: {LOG_PATH}")
    print(f"Thresholds used: {json.dumps({k: v.__dict__ for k, v in THRESHOLDS.items()}, indent=2)}")


if __name__ == "__main__":
    main()
