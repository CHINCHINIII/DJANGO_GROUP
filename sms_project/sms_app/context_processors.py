from .models import Contact, SMSMessage


def section_extent(request):
    """Counts used by the side tab rail (tab height follows how much is in each section)."""
    return {
        'rail_counts': {
            'history': SMSMessage.objects.count(),
            'contacts': Contact.objects.count(),
        }
    }
