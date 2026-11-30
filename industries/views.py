from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'My Industrial Units',
        'page_subtitle': 'Register and manage your industrial units.',
        'page_icon': 'factory',
        'page_message': 'Industrial unit management will be implemented in Phase 2.',
        'sidebar_label': 'Industrialist',
    })
