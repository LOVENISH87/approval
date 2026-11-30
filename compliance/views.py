from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def my_compliance(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Compliance Management',
        'page_subtitle': 'Track compliance obligations, renewals, and deadlines.',
        'page_icon': 'clipboard-check',
        'page_message': 'Compliance management will be implemented in Phase 3.',
        'sidebar_label': 'Industrialist',
    })

@login_required
def admin_rules(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Compliance Rules',
        'page_subtitle': 'Manage compliance rules and requirements.',
        'page_icon': 'shield-check',
        'page_message': 'Compliance rule management will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
