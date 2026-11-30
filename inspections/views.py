from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Inspections',
        'page_subtitle': 'Assigned inspections and site visit reports.',
        'page_icon': 'clipboard-list',
        'page_message': 'Inspection management will be implemented in Phase 3.',
        'sidebar_label': 'Inspector',
    })

@login_required
def detail(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Inspection Details',
        'page_subtitle': 'View inspection details and submit report.',
        'page_icon': 'clipboard-check',
        'page_message': 'Inspection detail will be implemented in Phase 3.',
        'sidebar_label': 'Inspector',
    })
