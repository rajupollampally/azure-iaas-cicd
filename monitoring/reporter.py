import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Environment, FileSystemLoader
from collector_utils import post_json

logger = logging.getLogger(__name__)


def render_report(template_name, context):
    env = Environment(loader=FileSystemLoader(os.path.dirname(__file__)), autoescape=True)
    template = env.get_template(template_name)
    return template.render(context)


def build_email(subject, body, from_address, to_addresses):
    message = MIMEMultipart('alternative')
    message['Subject'] = subject
    message['From'] = from_address
    message['To'] = ', '.join(to_addresses)
    message.attach(MIMEText(body, 'html'))
    return message


def send_email(smtp_host, smtp_port, from_address, to_addresses, message, username=None, password=None):
    try:
        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            smtp.starttls()
            if username and password:
                smtp.login(username, password)
            smtp.sendmail(from_address, to_addresses, message.as_string())
    except Exception as exc:
        logger.error('Failed to send email: %s', exc)


def post_teams_webhook(webhook_url, title, text):
    payload = {
        'text': f"**{title}**\n{text}"
    }
    return post_json(webhook_url, payload=payload)


def send_reports(config, environment, health_alerts, waste_df, raw_data):
    env_cfg = config['environments'][environment]
    report_context = {
        'environment': env_cfg['label'],
        'health_alerts': health_alerts,
        'waste_summary': waste_df.to_dict(orient='records') if not waste_df.empty else [],
        'raw_data': raw_data,
    }

    monitoring_html = render_report('monitoring_report.html', report_context)
    waste_html = render_report('waste_report.html', report_context)

    send_email(
        smtp_host=os.environ.get('SMTP_HOST', 'smtp.office365.com'),
        smtp_port=int(os.environ.get('SMTP_PORT', 587)),
        from_address=config['report']['from_address'],
        to_addresses=env_cfg['outlook']['monitoring_to'],
        message=build_email(f"{config['report']['subject_prefix']} - {env_cfg['label']} Monitoring", monitoring_html, config['report']['from_address'], env_cfg['outlook']['monitoring_to'])
    )

    send_email(
        smtp_host=os.environ.get('SMTP_HOST', 'smtp.office365.com'),
        smtp_port=int(os.environ.get('SMTP_PORT', 587)),
        from_address=config['report']['from_address'],
        to_addresses=env_cfg['outlook']['waste_to'],
        message=build_email(f"{config['report']['subject_prefix']} - {env_cfg['label']} Waste Report", waste_html, config['report']['from_address'], env_cfg['outlook']['waste_to'])
    )

    post_teams_webhook(env_cfg['teams']['monitoring_webhook'], f"{env_cfg['label']} Monitoring Report", f"Monitoring report for {env_cfg['label']} is delivered to email.")
    post_teams_webhook(env_cfg['teams']['waste_webhook'], f"{env_cfg['label']} Waste Report", f"Waste report for {env_cfg['label']} is delivered to email.")
