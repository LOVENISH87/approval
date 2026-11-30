from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Audit Logs',
        'page_subtitle': 'System activity and audit trail.',
        'page_icon': 'scroll-text',
        'page_message': 'Audit logs will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
