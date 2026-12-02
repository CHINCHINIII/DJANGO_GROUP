"""SMS provider integration (TextBee SMS gateway - https://textbee.dev/docs).

TextBee turns an Android phone into an SMS gateway. This app calls the
TextBee cloud REST API with an API key; TextBee forwards the message to the
linked Android phone, which sends it from its own SIM.

    GET  /api/v1/gateway/devices                                 list linked phones
    POST /api/v1/gateway/devices/{device_id}/send-sms            submit an SMS
    GET  /api/v1/gateway/devices/{device_id}/sms-batch/{batch}   check status
    Header: x-api-key: <TEXTBEE_API_KEY>

All provider communication lives here so views stay simple and the provider
can be mocked in tests. Credentials come from environment variables only.
"""
import logging
import re

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

BASE_URL = 'https://api.textbee.dev/api/v1/gateway'
E164_PATTERN = re.compile(r'^\+[1-9]\d{7,14}$')
MAX_SMS_LENGTH = 1600

# TextBee message status -> our SMSMessage.status
STATUS_MAP = {
    'pending': 'queued',
    'processing': 'sending',
    'dispatched': 'sending',
    'sent': 'sent',
    'delivered': 'delivered',
    'failed': 'failed',
    'delivery_failed': 'undelivered',
}


class SMSError(Exception):
    """Raised with a user-friendly message that is safe to display (never contains the API key)."""


def normalize_phone_number(raw):
    """Convert user input to E.164 format (e.g. +639171234567).

    Accepts spaces, dashes, dots and parentheses. Local numbers starting
    with 0 are converted using SMS_DEFAULT_COUNTRY_CODE (63 = Philippines).
    Raises ValueError with an explanation when the number is invalid.
    """
    if raw is None or not str(raw).strip():
        raise ValueError('Please enter the recipient phone number.')

    number = re.sub(r'[\s\-\.\(\)]', '', str(raw).strip())

    if number.startswith('00'):
        number = '+' + number[2:]
    elif number.startswith('0'):
        number = '+' + settings.SMS_DEFAULT_COUNTRY_CODE + number[1:]
    elif not number.startswith('+'):
        number = '+' + number

    if not E164_PATTERN.match(number):
        raise ValueError(
            'Invalid phone number. Use international format such as '
            '+639171234567 or a local number such as 09171234567.'
        )
    return number


def _api_key():
    key = settings.TEXTBEE_API_KEY.strip()
    if not key:
        raise SMSError('SMS provider is not configured. Set TEXTBEE_API_KEY in your .env file.')
    return key


def _headers(key):
    return {'x-api-key': key, 'Accept': 'application/json'}


def _request(method, url, key, **kwargs):
    """Make an HTTP call to TextBee and convert network problems into SMSError."""
    try:
        return requests.request(method, url, headers=_headers(key), timeout=settings.SMS_TIMEOUT, **kwargs)
    except requests.Timeout as exc:
        raise SMSError('The SMS provider took too long to respond. Please try again.') from exc
    except requests.RequestException as exc:
        logger.warning('Could not reach TextBee: %s', type(exc).__name__)
        raise SMSError(
            'Could not connect to the SMS provider. Check your internet connection and try again.'
        ) from exc


def _reason(response):
    """Extract TextBee's error text from a response body (may not be JSON)."""
    try:
        body = response.json()
    except ValueError:
        return ''
    if not isinstance(body, dict):
        return ''
    parts = []
    for key in ('error', 'message'):
        value = body.get(key)
        if isinstance(value, list):
            parts.extend(str(v) for v in value)
        elif value:
            parts.append(str(value))
    return '; '.join(dict.fromkeys(parts))[:200]


def _check_http_errors(response):
    status = response.status_code
    if status in (200, 201):
        return
    reason = _reason(response)
    lower = reason.lower()
    logger.warning('TextBee HTTP %s: %s', status, reason)
    if status == 401:
        raise SMSError('Authentication with the SMS provider failed. Check TEXTBEE_API_KEY.')
    if status == 403:
        raise SMSError('The SMS provider refused the request. Your TextBee account may not be allowed to send yet.')
    if status == 404:
        raise SMSError('TextBee could not find the phone in TEXTBEE_DEVICE_ID. Copy the device ID again from the dashboard.')
    if status == 429:
        raise SMSError('The TextBee sending limit was reached (free plan has daily/monthly limits). Try again later.')
    if status >= 500:
        raise SMSError(f'The SMS provider had a server error (HTTP {status}). Try again later.')
    if 'device' in lower and ('enabled' in lower or 'disabled' in lower or 'not found' in lower):
        raise SMSError('No phone is connected to TextBee. Open the TextBee app on the Android phone and make sure it is enabled.')
    if 'verif' in lower:
        raise SMSError('Your TextBee account email is not verified yet. Check your inbox for the verification link.')
    if 'recipient' in lower or 'number' in lower:
        raise SMSError('The SMS provider says the recipient phone number is invalid.')
    raise SMSError(f'The SMS provider rejected the message. Reason: {reason or "unknown error"}')


def _json_data(response):
    try:
        return response.json()['data']
    except (ValueError, KeyError, TypeError) as exc:
        raise SMSError('The SMS provider sent an unexpected response.') from exc


def get_device_id(key):
    """Use TEXTBEE_DEVICE_ID, or look up the first enabled phone on the account."""
    configured = settings.TEXTBEE_DEVICE_ID.strip()
    if configured:
        return configured
    response = _request('GET', f'{BASE_URL}/devices', key)
    _check_http_errors(response)
    devices = _json_data(response) or []
    for device in devices:
        if isinstance(device, dict) and device.get('enabled') and device.get('_id'):
            return str(device['_id'])
    raise SMSError('No phone is connected to TextBee. Install the TextBee app on an Android phone and link it to your account.')


def send_sms(to, body):
    """Submit an SMS to TextBee. Returns (batch_id, device_id, status).

    A successful call only means TextBee QUEUED the message for the phone
    to send; it does not mean the message was delivered.
    """
    key = _api_key()
    device_id = get_device_id(key)
    response = _request('POST', f'{BASE_URL}/devices/{device_id}/send-sms', key,
                        json={'recipients': [to], 'message': body})
    _check_http_errors(response)
    data = _json_data(response)
    if not isinstance(data, dict) or not data.get('success'):
        reason = str((data or {}).get('message') or '') if isinstance(data, dict) else ''
        raise SMSError(f'The SMS provider rejected the message. Reason: {reason or "unknown error"}')
    return str(data.get('smsBatchId') or ''), device_id, 'queued'


def fetch_status(batch_id, device_id):
    """Ask TextBee for the latest status of a batch. Returns (status, error_text)."""
    key = _api_key()
    response = _request('GET', f'{BASE_URL}/devices/{device_id}/sms-batch/{batch_id}', key)
    _check_http_errors(response)
    data = _json_data(response)
    if not isinstance(data, dict):
        raise SMSError('The SMS provider sent an unexpected response.')

    # We send one recipient per batch, so the first message carries the status.
    messages = data.get('messages') or []
    if messages and isinstance(messages[0], dict):
        msg = messages[0]
        status = STATUS_MAP.get(str(msg.get('status', '')).lower(), 'queued')
        error_text = str(msg.get('errorMessage') or msg.get('errorName') or '') if status in ('failed', 'undelivered') else ''
        return status, error_text

    batch = data.get('batch') or {}
    if batch.get('deliveredCount'):
        return 'delivered', ''
    if batch.get('failureCount'):
        return 'failed', ''
    if batch.get('sentCount'):
        return 'sent', ''
    return STATUS_MAP.get(str(batch.get('status', '')).lower(), 'queued'), ''
