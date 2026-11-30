from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def my_grievances(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Grievances',
        'page_subtitle': 'Submit and track grievances.',
        'page_icon': 'message-square-warning',
        'page_message': 'Grievance management will be implemented in Phase 3.',
        'sidebar_label': 'Industrialist',
    })

@login_required
def admin_list(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Grievance Management',
        'page_subtitle': 'Review and resolve grievances across departments.',
        'page_icon': 'message-square-warning',
        'page_message': 'Grievance administration will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
