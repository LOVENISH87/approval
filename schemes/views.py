from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def list_view(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Government Schemes',
        'page_subtitle': 'Discover government schemes and support programs.',
        'page_icon': 'landmark',
        'page_message': 'Scheme discovery will be implemented in Phase 3.',
        'sidebar_label': 'Industrialist',
    })

def public_list(request, *args, **kwargs):
    return render(request, 'schemes/public_list.html', {
        'page_title': 'Government Schemes',
    })

@login_required
def admin_list(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Scheme Management',
        'page_subtitle': 'Manage government schemes and eligibility criteria.',
        'page_icon': 'landmark',
        'page_message': 'Scheme administration will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
