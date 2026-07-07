# Real-Time Cloud Monitoring & Alerting Framework

A Python + Streamlit observability project that simulates enterprise cloud monitoring, alerting, structured logs, and incident reporting.

## Project Objective

This project demonstrates how a DevOps/SRE team can monitor cloud services in real time using Python. It tracks CPU usage, memory usage, disk usage, latency, error rate, and request volume. When service metrics cross defined thresholds, the system generates warning and critical alerts, writes structured logs, and displays everything in an interactive Streamlit dashboard.

## Why This Project Is Useful

The project is suitable for a GitHub portfolio because it shows practical enterprise experience in:

- Cloud observability
- Real-time monitoring logic
- Dashboard development
- Alerting rules
- Structured log analysis
- Incident reporting
- Python automation
- DevOps/SRE workflows

## Architecture

```text
Synthetic Cloud Metrics Dataset
        |
        v
Python Monitoring Engine
        |
        +--> Alert Engine
        |       |
        |       +--> outputs/alerts.csv
        |
        +--> Structured Log Generator
        |       |
        |       +--> logs/monitoring.log
        |
        +--> Incident Report Generator
                |
                +--> outputs/incident_report.json
        |
        v
Streamlit Dashboard
```

## Repository Structure

```text
real-time-cloud-monitoring-alerting-streamlit/
│
├── README.md
├── requirements.txt
│
├── data/
│   ├── cloud_metrics_sample.csv
│   └── README_dataset.md
│
├── src/
│   ├── alert_engine.py
│   ├── generate_dataset.py
│   └── run_monitoring.py
│
├── dashboard/
│   └── streamlit_app.py
│
├── outputs/
│   ├── alerts.csv
│   ├── health_summary.csv
│   └── incident_report.json
│
├── logs/
│   └── monitoring.log
│
└── docs/
    ├── enterprise_use_case.md
    └── sample_incident_report.md
```

## Dataset

The dataset is generated using Python. It contains one-minute cloud service metrics for four microservices:

- auth-service
- payment-service
- order-service
- notification-service

Main columns:

- timestamp
- service
- cpu_usage
- memory_usage
- disk_usage
- latency_ms
- error_rate
- requests_per_min

The dataset includes normal operating periods and injected incident windows so that dashboard alerts can be demonstrated.

## Alert Rules

| Metric | Warning Threshold | Critical Threshold |
|---|---:|---:|
| CPU usage | ≥ 80% | ≥ 90% |
| Memory usage | ≥ 82% | ≥ 92% |
| Disk usage | ≥ 78% | ≥ 90% |
| Latency | ≥ 450 ms | ≥ 700 ms |
| Error rate | ≥ 3% | ≥ 6% |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/real-time-cloud-monitoring-alerting-streamlit.git
cd real-time-cloud-monitoring-alerting-streamlit
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

### 3. Activate virtual environment

For Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Run the Project

### Step 1: Generate dataset

```bash
python src/generate_dataset.py
```

### Step 2: Run monitoring and generate outputs

```bash
python src/run_monitoring.py
```

This creates:

- `outputs/alerts.csv`
- `outputs/health_summary.csv`
- `outputs/incident_report.json`
- `logs/monitoring.log`

### Step 3: Launch Streamlit dashboard

```bash
streamlit run dashboard/streamlit_app.py
```

## Dashboard Features

The Streamlit dashboard includes:

1. Service health snapshot
2. CPU, memory, disk, latency, error-rate, and request trends
3. Alert history
4. Critical and warning alert counters
5. Alert distribution by service
6. Alert distribution by metric
7. Structured monitoring logs
8. Incident report viewer
9. Raw dataset explorer

## Example Alert Output

```text
CRITICAL: cpu_usage reached 94.20% for payment-service
WARNING: latency_ms reached 510.30ms for auth-service
CRITICAL: error_rate reached 7.40% for order-service
```

## Enterprise Positioning

This project simulates a real enterprise observability workflow where DevOps and SRE teams monitor microservices, detect degraded performance, investigate logs, and respond to incidents. It can be extended to connect with Prometheus, Grafana, Loki, AWS CloudWatch, Azure Monitor, or Google Cloud Monitoring.

## Future Enhancements

- Add anomaly detection using machine learning
- Add email/Slack alert notifications
- Add Docker deployment
- Add Prometheus and Grafana integration
- Add OpenTelemetry traces
- Add Kubernetes deployment example

## License

MIT License
