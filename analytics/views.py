from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def dashboard(request, *args, **kwargs):
    return render(request, 'includes/placeholder.html', {
        'page_title': 'Analytics',
        'page_subtitle': 'Platform analytics and performance insights.',
        'page_icon': 'bar-chart-3',
        'page_message': 'Analytics dashboard will be implemented in Phase 4.',
        'sidebar_label': 'Administration',
    })
