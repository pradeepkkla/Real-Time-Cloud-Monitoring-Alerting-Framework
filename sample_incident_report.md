# Sample Incident Report

## Incident Title

Critical latency and CPU utilisation spike detected in cloud service.

## Detection Source

Real-Time Cloud Monitoring & Alerting Framework.

## Detection Signals

- CPU utilisation above critical threshold
- Memory utilisation above warning or critical threshold
- Latency above acceptable service threshold
- Error rate above reliability threshold

## Impact

The affected service may experience degraded user experience, slow API responses, failed transactions, and reduced reliability.

## Immediate Action

1. Validate whether the affected service recently received a new deployment.
2. Check structured logs for error bursts.
3. Scale service replicas if CPU or memory pressure remains high.
4. Review database, queue, and external API dependencies.
5. Roll back the release if error rate increased after deployment.

## Long-Term Prevention

- Improve autoscaling policies.
- Add service-level objectives for latency and error rate.
- Add anomaly detection for early incident prediction.
- Integrate dashboard with Prometheus/Grafana in a production version.
