from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Departments',
        'page_subtitle': 'Manage government departments and assignments.',
        'page_icon': 'building',
        'page_message': 'Department management will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
