from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def catalogue(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Approval Catalogue',
        'page_subtitle': 'Browse available approvals and start applications.',
        'page_icon': 'book-open',
        'page_message': 'Approval catalogue and application flow will be implemented in Phase 2.',
        'sidebar_label': 'Industrialist',
    })

@login_required
def my_applications(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'My Applications',
        'page_subtitle': 'Track your submitted approval applications.',
        'page_icon': 'files',
        'page_message': 'Application tracking will be implemented in Phase 2.',
        'sidebar_label': 'Industrialist',
    })

@login_required
def detail(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Application Details',
        'page_subtitle': 'View application status and departmental reviews.',
        'page_icon': 'file-text',
        'page_message': 'Application detail view will be implemented in Phase 2.',
        'sidebar_label': 'Industrialist',
    })

@login_required
def officer_assigned(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Assigned Applications',
        'page_subtitle': 'Applications assigned to your department for review.',
        'page_icon': 'inbox',
        'page_message': 'Officer review queue will be implemented in Phase 3.',
        'sidebar_label': 'Officer',
    })

@login_required
def officer_review(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Review Application',
        'page_subtitle': 'Review application details and take action.',
        'page_icon': 'clipboard-check',
        'page_message': 'Officer review interface will be implemented in Phase 3.',
        'sidebar_label': 'Officer',
    })

@login_required
def admin_catalogue(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Approval Catalogue Management',
        'page_subtitle': 'Manage approval types and requirements.',
        'page_icon': 'book-open',
        'page_message': 'Admin catalogue management will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
