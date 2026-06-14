import requests
import logging

logger = logging.getLogger(__name__)


def request_json(url, headers=None, params=None, timeout=30):
    try:
        response = requests.get(url, headers=headers or {}, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as exc:
        logger.error('Request failed for %s: %s', url, exc)
        return {}


def post_json(url, headers=None, payload=None, timeout=30):
    try:
        response = requests.post(url, headers=headers or {}, json=payload or {}, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as exc:
        logger.error('POST failed for %s: %s', url, exc)
        return {}
