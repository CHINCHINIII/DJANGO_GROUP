"""Automated tests covering the test cases required by the assignment.

The TextBee API is mocked (requests.request is patched), so these tests never
send real SMS and need no API key.  Run with:  python manage.py test
"""
from unittest import mock

import requests
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Contact, SMSMessage
from .services import BASE_URL, normalize_phone_number

FAKE_KEY = 'fake-k3y-do-not-leak'
TEXTBEE_OK = dict(TEXTBEE_API_KEY=FAKE_KEY, TEXTBEE_DEVICE_ID='dev123', SMS_TIMEOUT=5)


def fake_response(status=200, json_body=None, text=None):
    resp = mock.Mock(status_code=status)
    if json_body is None:
        resp.json.side_effect = ValueError('not json')
    else:
        resp.json.return_value = json_body
    return resp


SEND_OK = fake_response(200, {'data': {'success': True, 'message': 'SMS added to queue for processing',
                                       'smsBatchId': 'batch1', 'recipientCount': 1}})


class PhoneNormalizationTests(TestCase):
    def test_accepts_international_and_local_formats(self):
        self.assertEqual(normalize_phone_number('+63 917 123 4567'), '+639171234567')
        self.assertEqual(normalize_phone_number('09171234567'), '+639171234567')
        self.assertEqual(normalize_phone_number('639171234567'), '+639171234567')
        self.assertEqual(normalize_phone_number('(0917) 123-4567'), '+639171234567')

    def test_rejects_invalid_numbers(self):
        for bad in ['', '   ', 'abc', '12345', '+0123456789', '+1234567890123456']:
            with self.assertRaises(ValueError, msg=bad):
                normalize_phone_number(bad)


@override_settings(**TEXTBEE_OK)
@mock.patch('sms_app.services.requests.request')
class SendSMSViewTests(TestCase):
    url = reverse('sms_app:send_sms')

    def post(self, recipient='09171234567', message='Hello from Django'):
        return self.client.post(self.url, {'recipient': recipient, 'message': message}, follow=True)

    def test_form_page_loads_with_csrf(self, req):
        resp = self.client.get(self.url)
        self.assertContains(resp, 'csrfmiddlewaretoken')
        self.assertContains(resp, 'Send SMS')

    def test_valid_submission_reports_submitted_not_delivered(self, req):
        req.return_value = SEND_OK
        resp = self.post()
        req.assert_called_once_with(
            'POST', f'{BASE_URL}/devices/dev123/send-sms',
            headers={'x-api-key': FAKE_KEY, 'Accept': 'application/json'}, timeout=5,
            json={'recipients': ['+639171234567'], 'message': 'Hello from Django'})
        self.assertContains(resp, 'submitted to TextBee')
        self.assertContains(resp, 'Delivery is not yet confirmed')
        sms = SMSMessage.objects.get()
        self.assertEqual((sms.status, sms.provider_sid, sms.device_id), ('queued', 'batch1', 'dev123'))

    @override_settings(TEXTBEE_DEVICE_ID='')
    def test_device_lookup_when_no_device_id(self, req):
        devices = fake_response(200, {'data': [{'_id': 'off', 'enabled': False}, {'_id': 'phone1', 'enabled': True}]})
        req.side_effect = [devices, SEND_OK]
        self.post()
        self.assertEqual(req.call_args_list[1].args[1], f'{BASE_URL}/devices/phone1/send-sms')

    @override_settings(TEXTBEE_DEVICE_ID='')
    def test_no_phone_linked(self, req):
        req.return_value = fake_response(200, {'data': []})
        self.assertContains(self.post(), 'No phone is connected to TextBee')

    def test_empty_phone_number_rejected(self, req):
        resp = self.post(recipient='')
        self.assertContains(resp, 'Please enter the recipient phone number.')
        req.assert_not_called()
        self.assertFalse(SMSMessage.objects.exists())

    def test_empty_message_rejected(self, req):
        self.assertContains(self.post(message='   '), 'Message cannot be empty')
        req.assert_not_called()

    def test_invalid_phone_number_rejected(self, req):
        self.assertContains(self.post(recipient='12ab'), 'Invalid phone number')
        req.assert_not_called()

    def test_too_long_message_rejected(self, req):
        self.assertContains(self.post(message='x' * 1601), 'Message is too long')
        req.assert_not_called()

    @override_settings(TEXTBEE_API_KEY='')
    def test_missing_credentials_handled(self, req):
        self.assertContains(self.post(), 'SMS provider is not configured')
        req.assert_not_called()
        self.assertEqual(SMSMessage.objects.get().status, 'not_sent')

    def test_incorrect_credentials_do_not_leak_key(self, req):
        req.return_value = fake_response(401, {'error': 'Unauthorized'})
        resp = self.post()
        self.assertContains(resp, 'Authentication with the SMS provider failed')
        self.assertNotContains(resp, FAKE_KEY)

    def test_unknown_device(self, req):
        req.return_value = fake_response(404, {'error': 'Not found'})
        self.assertContains(self.post(), 'could not find the phone')

    def test_rate_limit(self, req):
        req.return_value = fake_response(429, {'error': 'Too many requests'})
        self.assertContains(self.post(), 'sending limit was reached')

    def test_provider_rejection_shows_reason(self, req):
        req.return_value = fake_response(400, {'error': 'Something odd'})
        self.assertContains(self.post(), 'Reason: Something odd')

    def test_success_false_is_failure(self, req):
        req.return_value = fake_response(200, {'data': {'success': False, 'message': 'Queue full'}})
        self.assertContains(self.post(), 'Queue full')
        self.assertEqual(SMSMessage.objects.get().status, 'not_sent')

    def test_server_error_and_bad_json(self, req):
        req.return_value = fake_response(503)
        self.assertContains(self.post(), 'server error')
        req.return_value = fake_response(200)
        self.assertContains(self.post(), 'unexpected response')

    def test_network_error_handled(self, req):
        req.side_effect = requests.ConnectionError('no network')
        self.assertContains(self.post(), 'Could not connect to the SMS provider')

    def test_timeout_handled(self, req):
        req.side_effect = requests.Timeout()
        self.assertContains(self.post(), 'took too long')

    def test_contact_prefills_recipient(self, req):
        c = Contact.objects.create(name='Ana', phone_number='+639171234567')
        self.assertContains(self.client.get(self.url, {'contact': c.pk}), 'value="+639171234567"')


@override_settings(**TEXTBEE_OK)
class HistoryAndStatusTests(TestCase):
    def setUp(self):
        self.sms = SMSMessage.objects.create(recipient='+639171234567', body='Hi', status='queued',
                                             provider_sid='batch1', device_id='dev123')
        SMSMessage.objects.create(recipient='+639171234568', body='Fail', status='not_sent', error_message='x')

    def test_history_shows_stats_and_filter(self):
        resp = self.client.get(reverse('sms_app:history'))
        self.assertEqual(resp.context['stats'], {'total': 2, 'delivered': 0, 'pending': 1, 'failed': 1})
        resp = self.client.get(reverse('sms_app:history'), {'status': 'queued'})
        self.assertEqual(list(resp.context['sms_list']), [self.sms])

    @mock.patch('sms_app.services.requests.request')
    def test_refresh_status_updates_to_delivered(self, req):
        req.return_value = fake_response(200, {'data': {'batch': {'status': 'completed'},
                                                        'messages': [{'status': 'delivered'}]}})
        resp = self.client.post(reverse('sms_app:refresh_status', args=[self.sms.pk]), follow=True)
        self.assertEqual(req.call_args.args[1], f'{BASE_URL}/devices/dev123/sms-batch/batch1')
        self.sms.refresh_from_db()
        self.assertEqual(self.sms.status, 'delivered')
        self.assertContains(resp, 'Delivered')

    @mock.patch('sms_app.services.requests.request')
    def test_refresh_status_failed_saves_reason(self, req):
        req.return_value = fake_response(200, {'data': {'messages': [{'status': 'failed', 'errorMessage': 'No service'}]}})
        self.client.post(reverse('sms_app:refresh_status', args=[self.sms.pk]))
        self.sms.refresh_from_db()
        self.assertEqual((self.sms.status, self.sms.error_message), ('failed', 'No service'))

    def test_refresh_requires_post(self):
        resp = self.client.get(reverse('sms_app:refresh_status', args=[self.sms.pk]))
        self.assertEqual(resp.status_code, 405)


class ContactTests(TestCase):
    def test_add_contact_normalizes_number(self):
        self.client.post(reverse('sms_app:contacts'), {'name': 'Ben', 'phone_number': '0917 123 4567'})
        self.assertEqual(Contact.objects.get().phone_number, '+639171234567')

    def test_duplicate_and_invalid_contacts_rejected(self):
        Contact.objects.create(name='Ben', phone_number='+639171234567')
        resp = self.client.post(reverse('sms_app:contacts'), {'name': 'B2', 'phone_number': '09171234567'})
        self.assertContains(resp, 'already exists')
        resp = self.client.post(reverse('sms_app:contacts'), {'name': 'C', 'phone_number': 'abc'})
        self.assertContains(resp, 'Invalid phone number')
        self.assertEqual(Contact.objects.count(), 1)

    def test_delete_contact(self):
        c = Contact.objects.create(name='Ben', phone_number='+639171234567')
        self.client.post(reverse('sms_app:contact_delete', args=[c.pk]))
        self.assertFalse(Contact.objects.exists())
