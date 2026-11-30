from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Notifications',
        'page_subtitle': 'Your recent notifications and updates.',
        'page_icon': 'bell',
        'page_message': 'Notifications will be implemented in Phase 4.',
        'sidebar_label': 'Navigation',
    })
