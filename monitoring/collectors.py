import logging
from datetime import datetime, timedelta
from collector_utils import request_json

logger = logging.getLogger(__name__)


def collect_splunk_health(config):
    url = f"{config['base_url'].rstrip('/')}/services/search/jobs"
    headers = {'Authorization': f"Bearer {config['token']}"}
    query = 'search index=main severity=high OR severity=critical | stats count by host, sourcetype'
    params = {'search': query, 'output_mode': 'json'}
    return request_json(url, headers=headers, params=params)


def collect_prometheus_metrics(config, cluster_name):
    now = int(datetime.utcnow().timestamp())
    start = now - 86400
    url = f"{config['base_url'].rstrip('/')}/api/v1/query_range"
    queries = {
        'container_restarts': 'increase(kube_pod_container_status_restarts_total[24h])',
        'node_ready': 'sum(kube_node_status_condition{condition="Ready",status="true"}) by (cluster)',
    }
    data = {}
    for metric, expr in queries.items():
        params = {'query': expr, 'start': start, 'end': now, 'step': 3600}
        data[metric] = request_json(url, params=params)
    return data


def collect_grafana_panels(config, dashboard_uid):
    url = f"{config['base_url'].rstrip('/')}/api/dashboards/uid/{dashboard_uid}"
    headers = {'Authorization': f"Bearer {config['api_key']}"}
    return request_json(url, headers=headers)


def collect_dynatrace_problems(config):
    url = f"{config['base_url'].rstrip('/')}/api/v2/problems"
    headers = {'Authorization': f"Api-Token {config['api_token']}"}
    params = {'pageSize': 100, 'severity': 'ERROR,AVAILABILITY,PERFORMANCE'}
    return request_json(url, headers=headers, params=params)


def collect_datadog_events(config):
    url = f"{config['base_url'].rstrip('/')}/api/v1/events"
    headers = {'DD-API-KEY': config['api_key'], 'DD-APPLICATION-KEY': config['app_key']}
    since = int((datetime.utcnow() - timedelta(days=1)).timestamp())
    params = {'start': since, 'priority': 'all', 'sources': 'kubernetes,aws,rds'}
    return request_json(url, headers=headers, params=params)
