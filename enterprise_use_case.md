# Enterprise Use Case

## Business Context

Modern cloud applications run across several services such as authentication, payment, order management, notification, and API gateway layers. In enterprise environments, DevOps and Site Reliability Engineering teams need continuous visibility into infrastructure and application health. This project simulates that workflow using a lightweight Python and Streamlit implementation.

## Observability Scope

The framework monitors the following signals:

- CPU utilisation
- Memory utilisation
- Disk utilisation
- Request latency
- Error rate
- Request volume
- Service health status
- Warning and critical alerts
- Structured application logs

## Enterprise Value

The project demonstrates practical enterprise skills:

1. Building a monitoring pipeline using Python.
2. Applying threshold-based alerting logic.
3. Creating structured JSON-style logs for troubleshooting.
4. Producing incident summaries for SRE teams.
5. Visualising service health using a dashboard.
6. Supporting cloud operations, DevOps, and observability workflows.

## Example Scenario

A payment service experiences a sudden CPU spike, memory pressure, and high API latency. The monitoring engine detects threshold violations, generates critical alerts, stores them in `outputs/alerts.csv`, writes structured log events into `logs/monitoring.log`, and updates the Streamlit dashboard. The SRE team can then review the incident report and follow remediation guidance.

## Skills Demonstrated

- Python data engineering
- Streamlit dashboard development
- Log generation and parsing
- Alert rules and incident handling
- Cloud observability concepts
- SRE-style monitoring workflow
- GitHub documentation and reproducible project setup
