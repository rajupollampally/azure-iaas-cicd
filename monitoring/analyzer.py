import pandas as pd
from datetime import datetime


def build_cluster_health_summary(prometheus_data, dynatrace_data, datadog_data):
    problems = []
    events = []

    if dynatrace_data.get('items'):
        for item in dynatrace_data['items']:
            problems.append({
                'id': item.get('id'),
                'severity': item.get('severity'),
                'title': item.get('title'),
                'status': item.get('status'),
                'impact': item.get('impact'),
                'started': item.get('startTime')
            })

    if datadog_data.get('events'):
        for event in datadog_data['events']:
            events.append({
                'id': event.get('id'),
                'alert_type': event.get('alert_type'),
                'title': event.get('title'),
                'text': event.get('text'),
                'date_happened': event.get('date_happened')
            })

    restart_counts = 0
    if prometheus_data.get('container_restarts', {}).get('data', {}).get('result'):
        for series in prometheus_data['container_restarts']['data']['result']:
            values = series.get('values', [])
            if values:
                restart_counts += int(values[-1][1])

    health = {
        'problems': pd.DataFrame(problems),
        'events': pd.DataFrame(events),
        'container_restarts': restart_counts,
        'report_time': datetime.utcnow().isoformat() + 'Z'
    }
    return health


def analyze_resource_waste(storage_data, vm_data, tag_owner_map, threshold_gb):
    rows = []
    for item in storage_data:
        if item.get('unused_gb', 0) >= threshold_gb:
            rows.append({
                'resource_id': item.get('id'),
                'owner': item.get('owner'),
                'environment': item.get('environment'),
                'unused_gb': item.get('unused_gb'),
                'tags': item.get('tags'),
                'reason': 'Unused storage'
            })

    for vm in vm_data:
        if not vm.get('in_use'):
            rows.append({
                'resource_id': vm.get('id'),
                'owner': vm.get('owner'),
                'environment': vm.get('environment'),
                'unused_gb': vm.get('estimated_cost_gb', 0),
                'tags': vm.get('tags'),
                'reason': 'Idle VM'
            })

    waste_df = pd.DataFrame(rows)
    if not waste_df.empty:
        waste_df['owner_email'] = waste_df['owner'].map(tag_owner_map)
    return waste_df


def summarize_health_report(health):
    alerts = []
    if not health['problems'].empty:
        critical = health['problems'][health['problems']['severity'].isin(['ERROR', 'CRITICAL'])]
        alerts.append({'type': 'Dynatrace', 'count': len(critical), 'details': critical.to_dict(orient='records')})
    if not health['events'].empty:
        urgent = health['events'][health['events']['alert_type'] != 'info']
        alerts.append({'type': 'Datadog', 'count': len(urgent), 'details': urgent.to_dict(orient='records')})
    if health['container_restarts'] > 0:
        alerts.append({'type': 'Kubernetes', 'count': health['container_restarts'], 'details': 'Container restarts detected'})
    return alerts
