from django.db import models


class Contact(models.Model):
    """A saved recipient so users don't have to retype phone numbers."""

    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.phone_number})'


class SMSMessage(models.Model):
    """One sending attempt, successful or not (used for history and status tracking)."""

    # "not_sent" is our own status for attempts that never reached the provider.
    # The others are mapped from TextBee's message statuses (see services.STATUS_MAP).
    STATUS_CHOICES = [
        ('not_sent', 'Not sent'),
                ('queued', 'Queued'),
        ('sending', 'Sending'),
        ('sent', 'Sent by phone'),
        ('delivered', 'Delivered'),
        ('undelivered', 'Undelivered'),
        ('failed', 'Failed'),
    ]
    FINAL_STATUSES = {'not_sent', 'delivered', 'undelivered', 'failed'}

    recipient = models.CharField(max_length=20)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_sent')
    provider_sid = models.CharField('TextBee batch ID', max_length=64, blank=True)
    device_id = models.CharField('TextBee device ID', max_length=64, blank=True)
    error_message = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient} - {self.status}'

    @property
    def ref(self):
        """Human-friendly reference number shown in the UI, e.g. TB-000042."""
        return f'TB-{self.pk:06d}' if self.pk else 'TB-NEW'

    @property
    def mark(self):
        """Shape of the status mark: filled (done), half (pending), struck (failed), hollow (not sent)."""
        if self.status == 'delivered':
            return 'filled'
        if self.status in ('failed', 'undelivered'):
            return 'struck'
        if self.status == 'not_sent':
            return 'hollow'
        return 'half'

    @property
    def is_final(self):
        return self.status in self.FINAL_STATUSES

