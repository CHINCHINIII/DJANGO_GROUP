from django import forms

from .models import Contact
from .services import MAX_SMS_LENGTH, normalize_phone_number


class SMSForm(forms.Form):
    recipient = forms.CharField(
        label='Recipient phone number',
        max_length=25,
        error_messages={'required': 'Please enter the recipient phone number.'},
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+639171234567 or 09171234567',
            'autocomplete': 'tel',
        }),
    )
    message = forms.CharField(
        label='Message',
        max_length=MAX_SMS_LENGTH,
        error_messages={
            'required': 'Message cannot be empty.',
            'max_length': f'Message is too long (maximum {MAX_SMS_LENGTH} characters).',
        },
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Type your message here...',
            'maxlength': MAX_SMS_LENGTH,
        }),
    )

    def clean_recipient(self):
        try:
            return normalize_phone_number(self.cleaned_data['recipient'])
        except ValueError as exc:
            raise forms.ValidationError(str(exc))

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if not message:
            raise forms.ValidationError('Message cannot be empty or only spaces.')
        return message


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'phone_number']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Juan Dela Cruz'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+639171234567'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name:
            raise forms.ValidationError('Name cannot be empty.')
        return name

    def clean_phone_number(self):
        try:
            number = normalize_phone_number(self.cleaned_data['phone_number'])
        except ValueError as exc:
            raise forms.ValidationError(str(exc))
        if Contact.objects.filter(phone_number=number).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('A contact with this phone number already exists.')
        return number
