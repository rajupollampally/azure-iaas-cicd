# Kubernetes Monitoring and Cost Reporting

This module is designed to collect metrics and alerts from:

- Splunk
- Prometheus
- Grafana
- Dynatrace
- Datadog

It produces daily reports for Dev/Stage and Prod environments with separate email destinations:

- Monitoring alerts and health reports
- Waste and idle resource notifications

## Structure

- `config.yaml` - environment-specific endpoints, credentials, and email recipients.
- `collectors.py` - API collectors for each monitoring service.
- `analyzer.py` - data analyzer for cluster health, storage waste, and cost-risk.
- `reporter.py` - generates HTML/PDF reports and sends Outlook/Teams notifications.
- `run_daily.py` - entry point for daily scheduled execution.
- `requirements.txt` - Python dependencies.

## Usage

1. Populate `config.yaml` with your monitoring and email configuration.
2. Install dependencies: `pip install -r requirements.txt`
3. Run daily: `python run_daily.py`

## Environments

- `dev` / `stage` / `prod` are supported via `config.yaml`.
- Each environment has separate recipients for monitoring and waste reports.
