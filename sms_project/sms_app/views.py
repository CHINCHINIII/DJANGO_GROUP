from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ContactForm, SMSForm
from .models import Contact, SMSMessage
from . import services


def send_sms_view(request):
    """Show the SMS form (GET) and process a submission (POST)."""
    if request.method == 'POST':
        form = SMSForm(request.POST)
        if form.is_valid():
            recipient = form.cleaned_data['recipient']
            body = form.cleaned_data['message']
            record = SMSMessage(recipient=recipient, body=body)
            try:
                batch_id, device_id, status = services.send_sms(recipient, body)
            except services.SMSError as exc:
                record.status = 'not_sent'
                record.error_message = str(exc)[:255]
                record.save()
                messages.error(request, f'Message was not sent: {exc}')
                return render(request, 'sms_app/send_sms.html', _form_context(form))

            record.provider_sid = batch_id
            record.device_id = device_id
            record.status = status
            record.save()
            messages.success(
                request,
                f'Message submitted to TextBee for {recipient} (status: '
                f'{record.get_status_display()}). Delivery is not yet confirmed - '
                'check the History page for updates.',
            )
            return redirect('sms_app:send_sms')
    else:
        initial = {}
        contact_id = request.GET.get('contact')
        if contact_id and contact_id.isdigit():
            contact = Contact.objects.filter(pk=contact_id).first()
            if contact:
                initial['recipient'] = contact.phone_number
        form = SMSForm(initial=initial)

    return render(request, 'sms_app/send_sms.html', _form_context(form))


def _form_context(form):
    return {
        'form': form,
        'contacts': Contact.objects.all(),
        'recent': SMSMessage.objects.all()[:5],
        'max_length': services.MAX_SMS_LENGTH,
    }


def history_view(request):
    """Dashboard of previous sending attempts with status counts."""
    status_filter = request.GET.get('status', '')
    qs = SMSMessage.objects.all()
    if status_filter in dict(SMSMessage.STATUS_CHOICES):
        qs = qs.filter(status=status_filter)

    counts = dict(SMSMessage.objects.values_list('status').annotate(c=Count('id')))
    stats = {
        'total': sum(counts.values()),
        'delivered': counts.get('delivered', 0),
        'pending': sum(counts.get(s, 0) for s in ('queued', 'sending', 'sent')),
        'failed': sum(counts.get(s, 0) for s in ('failed', 'undelivered', 'not_sent')),
    }
    status_tabs = [(value, label, counts.get(value, 0)) for value, label in SMSMessage.STATUS_CHOICES]
    return render(request, 'sms_app/history.html', {
        'sms_list': qs,
        'stats': stats,
        'status_tabs': status_tabs,
        'status_filter': status_filter,
    })


@require_POST
def refresh_status_view(request, pk):
    """Ask TextBee for the current delivery status of one message."""
    record = get_object_or_404(SMSMessage, pk=pk)
    if not record.provider_sid:
        messages.warning(request, 'This message never reached the provider, so it has no status to check.')
        return redirect('sms_app:history')
    try:
        status, error_text = services.fetch_status(record.provider_sid, record.device_id)
    except services.SMSError as exc:
        messages.error(request, f'Could not refresh status: {exc}')
        return redirect('sms_app:history')

    if status in dict(SMSMessage.STATUS_CHOICES):
        record.status = status
    if error_text:
        record.error_message = error_text[:255]
    record.save()
    messages.info(request, f'Status for {record.recipient} is now: {record.get_status_display()}.')
    return redirect('sms_app:history')


def contacts_view(request):
    """List contacts and add a new one."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f'Contact "{contact.name}" saved.')
            return redirect('sms_app:contacts')
    else:
        form = ContactForm()
    return render(request, 'sms_app/contacts.html', {
        'form': form,
        'contacts': Contact.objects.all(),
    })


@require_POST
def contact_delete_view(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    contact.delete()
    messages.success(request, f'Contact "{contact.name}" deleted.')
    return redirect('sms_app:contacts')
