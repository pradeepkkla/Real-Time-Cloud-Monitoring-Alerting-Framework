"""Alert evaluation rules for the cloud monitoring framework."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List


@dataclass(frozen=True)
class Threshold:
    warning: float
    critical: float
    unit: str
    direction: str = "greater_than"


THRESHOLDS: Dict[str, Threshold] = {
    "cpu_usage": Threshold(warning=80.0, critical=90.0, unit="%"),
    "memory_usage": Threshold(warning=82.0, critical=92.0, unit="%"),
    "disk_usage": Threshold(warning=78.0, critical=90.0, unit="%"),
    "latency_ms": Threshold(warning=450.0, critical=700.0, unit="ms"),
    "error_rate": Threshold(warning=3.0, critical=6.0, unit="%"),
}

REMEDIATION_GUIDE: Dict[str, str] = {
    "cpu_usage": "Scale service replicas, inspect CPU-heavy jobs, and validate autoscaling policy.",
    "memory_usage": "Check memory leaks, restart unhealthy pods, and review heap/container limits.",
    "disk_usage": "Rotate logs, clean temporary files, and expand persistent storage if required.",
    "latency_ms": "Inspect upstream dependencies, database response time, and recent deployments.",
    "error_rate": "Review application logs, rollback unstable release, and inspect failing endpoints.",
}


def classify_metric(metric: str, value: float) -> str:
    """Return OK, WARNING, or CRITICAL for a metric value."""
    threshold = THRESHOLDS[metric]
    if value >= threshold.critical:
        return "CRITICAL"
    if value >= threshold.warning:
        return "WARNING"
    return "OK"


def service_status(row: Dict[str, Any]) -> str:
    """Aggregate row-level service status from all thresholded metrics."""
    statuses = [classify_metric(metric, float(row[metric])) for metric in THRESHOLDS]
    if "CRITICAL" in statuses:
        return "critical"
    if "WARNING" in statuses:
        return "warning"
    return "healthy"


def evaluate_alerts(row: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Evaluate one monitoring row and return alert records."""
    alerts: List[Dict[str, Any]] = []
    timestamp = row["timestamp"]
    service = row["service"]

    for metric, threshold in THRESHOLDS.items():
        value = float(row[metric])
        severity = classify_metric(metric, value)
        if severity == "OK":
            continue

        limit = threshold.critical if severity == "CRITICAL" else threshold.warning
        alert_id = f"{service}-{metric}-{str(timestamp).replace(' ', 'T')}"
        alerts.append(
            {
                "alert_id": alert_id,
                "timestamp": timestamp,
                "service": service,
                "severity": severity,
                "metric": metric,
                "value": round(value, 3),
                "threshold": limit,
                "unit": threshold.unit,
                "message": f"{severity}: {metric} reached {value:.2f}{threshold.unit} for {service}",
                "remediation": REMEDIATION_GUIDE.get(metric, "Investigate service telemetry and recent changes."),
                "sla_impact": "High" if severity == "CRITICAL" else "Medium",
            }
        )
    return alerts


def evaluate_many(rows: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Evaluate a collection of monitoring rows."""
    all_alerts: List[Dict[str, Any]] = []
    for row in rows:
        all_alerts.extend(evaluate_alerts(row))
    return all_alerts
