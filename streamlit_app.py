"""Streamlit dashboard for Real-Time Cloud Monitoring & Alerting Framework."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Make src importable when app is launched from repo root.
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from src.alert_engine import THRESHOLDS, evaluate_many, service_status  # noqa: E402

DATA_PATH = ROOT / "data" / "cloud_metrics_sample.csv"
ALERTS_PATH = ROOT / "outputs" / "alerts.csv"
SUMMARY_PATH = ROOT / "outputs" / "health_summary.csv"
INCIDENT_PATH = ROOT / "outputs" / "incident_report.json"
LOG_PATH = ROOT / "logs" / "monitoring.log"

st.set_page_config(
    page_title="Cloud Observability Dashboard",
    page_icon="📡",
    layout="wide",
)


@st.cache_data
def load_metrics() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    df["computed_status"] = df.apply(lambda row: service_status(row.to_dict()), axis=1)
    return df


@st.cache_data
def load_alerts(df: pd.DataFrame) -> pd.DataFrame:
    if ALERTS_PATH.exists():
        alerts = pd.read_csv(ALERTS_PATH, parse_dates=["timestamp"])
        return alerts
    alerts = pd.DataFrame(evaluate_many(df.to_dict(orient="records")))
    if not alerts.empty:
        alerts["timestamp"] = pd.to_datetime(alerts["timestamp"])
    return alerts


@st.cache_data
def load_logs(limit: int = 300) -> pd.DataFrame:
    if not LOG_PATH.exists():
        return pd.DataFrame(columns=["timestamp", "service", "level", "status", "message"])

    records = []
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines()[-limit:]:
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return pd.DataFrame(records)


def severity_badge(value: str) -> str:
    if value == "CRITICAL":
        return "🚨 Critical"
    if value == "WARNING":
        return "⚠️ Warning"
    return "✅ OK"


def metric_card(label: str, value: str, help_text: str | None = None) -> None:
    st.metric(label=label, value=value, help=help_text)


def main() -> None:
    st.title("📡 Real-Time Cloud Monitoring & Alerting Framework")
    st.caption("Python + Streamlit observability dashboard for metrics, alerts, logs, and incident reporting.")

    df = load_metrics()
    alerts_df = load_alerts(df)
    logs_df = load_logs()

    with st.sidebar:
        st.header("Filters")
        services = sorted(df["service"].unique().tolist())
        selected_services = st.multiselect("Services", services, default=services)
        min_ts = df["timestamp"].min().to_pydatetime()
        max_ts = df["timestamp"].max().to_pydatetime()
        selected_range = st.slider("Time range", min_value=min_ts, max_value=max_ts, value=(min_ts, max_ts))
        severity_filter = st.multiselect("Alert severity", ["CRITICAL", "WARNING"], default=["CRITICAL", "WARNING"])

        st.divider()
        st.subheader("Alert thresholds")
        for metric, threshold in THRESHOLDS.items():
            st.write(f"**{metric}**: warning ≥ {threshold.warning}{threshold.unit}, critical ≥ {threshold.critical}{threshold.unit}")

    start_time, end_time = selected_range
    filtered = df[
        (df["service"].isin(selected_services))
        & (df["timestamp"] >= pd.Timestamp(start_time))
        & (df["timestamp"] <= pd.Timestamp(end_time))
    ].copy()

    filtered_alerts = alerts_df.copy()
    if not filtered_alerts.empty:
        filtered_alerts = filtered_alerts[
            (filtered_alerts["service"].isin(selected_services))
            & (filtered_alerts["timestamp"] >= pd.Timestamp(start_time))
            & (filtered_alerts["timestamp"] <= pd.Timestamp(end_time))
            & (filtered_alerts["severity"].isin(severity_filter))
        ]

    latest = filtered.sort_values("timestamp").groupby("service").tail(1)
    active_critical = 0 if filtered_alerts.empty else int((filtered_alerts["severity"] == "CRITICAL").sum())
    active_warning = 0 if filtered_alerts.empty else int((filtered_alerts["severity"] == "WARNING").sum())
    avg_latency = filtered["latency_ms"].mean() if not filtered.empty else 0
    avg_error_rate = filtered["error_rate"].mean() if not filtered.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Critical alerts", f"{active_critical:,}", "Number of critical alerts in selected window")
    with c2:
        metric_card("Warning alerts", f"{active_warning:,}", "Number of warning alerts in selected window")
    with c3:
        metric_card("Average latency", f"{avg_latency:.1f} ms", "Mean latency across selected services")
    with c4:
        metric_card("Average error rate", f"{avg_error_rate:.2f}%", "Mean error rate across selected services")

    st.divider()

    tab_overview, tab_alerts, tab_logs, tab_incident, tab_dataset = st.tabs(
        ["Overview", "Alerts", "Logs", "Incident Report", "Dataset"]
    )

    with tab_overview:
        st.subheader("Service health snapshot")
        if not latest.empty:
            health_cols = ["timestamp", "service", "computed_status", "cpu_usage", "memory_usage", "disk_usage", "latency_ms", "error_rate", "requests_per_min"]
            st.dataframe(latest[health_cols], use_container_width=True, hide_index=True)

        st.subheader("Metric trends")
        metric_choice = st.selectbox(
            "Select metric",
            ["cpu_usage", "memory_usage", "disk_usage", "latency_ms", "error_rate", "requests_per_min"],
            index=0,
        )
        fig = px.line(
            filtered,
            x="timestamp",
            y=metric_choice,
            color="service",
            markers=False,
            title=f"{metric_choice} over time",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Service comparison")
        comparison = filtered.groupby("service", as_index=False).agg(
            avg_cpu=("cpu_usage", "mean"),
            avg_memory=("memory_usage", "mean"),
            p95_latency=("latency_ms", lambda x: x.quantile(0.95)),
            avg_error_rate=("error_rate", "mean"),
            total_requests=("requests_per_min", "sum"),
        ).round(2)
        st.dataframe(comparison, use_container_width=True, hide_index=True)

    with tab_alerts:
        st.subheader("Alert history")
        if filtered_alerts.empty:
            st.success("No alerts found for the selected filters.")
        else:
            alert_display = filtered_alerts.copy()
            alert_display["severity_label"] = alert_display["severity"].apply(severity_badge)
            st.dataframe(
                alert_display[["timestamp", "service", "severity_label", "metric", "value", "threshold", "unit", "message", "remediation"]],
                use_container_width=True,
                hide_index=True,
            )

            st.subheader("Alert distribution")
            a1, a2 = st.columns(2)
            with a1:
                fig1 = px.bar(filtered_alerts.groupby(["service", "severity"]).size().reset_index(name="count"), x="service", y="count", color="severity", title="Alerts by service")
                st.plotly_chart(fig1, use_container_width=True)
            with a2:
                fig2 = px.bar(filtered_alerts.groupby(["metric", "severity"]).size().reset_index(name="count"), x="metric", y="count", color="severity", title="Alerts by metric")
                st.plotly_chart(fig2, use_container_width=True)

    with tab_logs:
        st.subheader("Structured monitoring logs")
        if logs_df.empty:
            st.warning("No log file found. Run `python src/run_monitoring.py` first.")
        else:
            log_filtered = logs_df[logs_df["service"].isin(selected_services)].copy()
            if "timestamp" in log_filtered.columns:
                log_filtered["timestamp"] = pd.to_datetime(log_filtered["timestamp"], errors="coerce")
                log_filtered = log_filtered[(log_filtered["timestamp"] >= pd.Timestamp(start_time)) & (log_filtered["timestamp"] <= pd.Timestamp(end_time))]
            st.dataframe(log_filtered.tail(300), use_container_width=True, hide_index=True)

    with tab_incident:
        st.subheader("Incident summary")
        if INCIDENT_PATH.exists():
            incident = json.loads(INCIDENT_PATH.read_text(encoding="utf-8"))
            st.json(incident)
        else:
            st.warning("No incident report found. Run `python src/run_monitoring.py` first.")

        st.subheader("SRE-style interpretation")
        st.write(
            "The dashboard helps DevOps/SRE teams identify overloaded services, review alert severity, inspect structured logs, and prioritise remediation based on service impact. "
            "Critical alerts should be investigated first because they may affect SLA/SLO reliability targets."
        )

    with tab_dataset:
        st.subheader("Raw monitoring dataset")
        st.dataframe(filtered, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
