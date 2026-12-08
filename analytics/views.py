from collections import Counter
from statistics import median

from django.db.models import Count
from django.shortcuts import render

from accounts.decorators import admin_required
from approvals.models import Application
from compliance.models import ComplianceRecord
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview


def _days(start, end):
    return (end - start).total_seconds() / 86400


def _turnaround(values):
    if not values:
        return {'count': 0, 'median': None, 'average': None}
    return {
        'count': len(values),
        'median': round(median(values), 1),
        'average': round(sum(values) / len(values), 1),
    }


@admin_required
def dashboard(request):
    total_businesses = IndustrialUnit.objects.count()
    total_apps = Application.objects.count()
    approved = Application.objects.filter(status='approved').count()
    pending = Application.objects.filter(status__in=['submitted', 'under_review', 'changes_requested']).count()
    rejected = Application.objects.filter(status='rejected').count()
    approval_rate = round((approved / total_apps) * 100) if total_apps else 0
    overdue = ComplianceRecord.objects.filter(status__in=['overdue', 'expired']).count()

    # apps over time by month
    months = Counter()
    for dt in Application.objects.values_list('created_at', flat=True):
        if dt:
            months[dt.strftime('%Y-%m')] += 1
    month_labels = sorted(months.keys())[-6:]
    month_values = [months[m] for m in month_labels]

    # dept workload
    dept_counts = DepartmentalReview.objects.values('department__name').annotate(c=Count('id')).order_by('-c')
    dept_labels = [d['department__name'] for d in dept_counts]
    dept_values = [d['c'] for d in dept_counts]

    status_labels = ['Approved', 'Pending/Review', 'Rejected', 'Draft']
    status_values = [approved, pending, rejected, Application.objects.filter(status='draft').count()]

    # decision turnaround: submitted_at -> decided_at
    turnaround = _turnaround([
        _days(submitted, decided)
        for submitted, decided in Application.objects.filter(
            submitted_at__isnull=False, decided_at__isnull=False
        ).values_list('submitted_at', 'decided_at')
    ])

    # same measure, attributed to every department that reviewed the application
    dept_durations = {}
    seen = set()
    rows = DepartmentalReview.objects.filter(
        application__submitted_at__isnull=False, application__decided_at__isnull=False
    ).values_list('department__name', 'application_id', 'application__submitted_at', 'application__decided_at')
    for dept_name, app_id, submitted, decided in rows:
        key = (dept_name, app_id)
        if key in seen:
            continue
        seen.add(key)
        dept_durations.setdefault(dept_name, []).append(_days(submitted, decided))
    dept_turnaround = [
        {'department': name, **_turnaround(durations)}
        for name, durations in sorted(dept_durations.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]

    context = {
        'total_businesses': total_businesses,
        'total_apps': total_apps,
        'approval_rate': approval_rate,
        'pending': pending,
        'overdue': overdue,
        'month_labels': month_labels,
        'month_values': month_values,
        'dept_labels': dept_labels,
        'dept_values': dept_values,
        'status_labels': status_labels,
        'status_values': status_values,
        'turnaround': turnaround,
        'dept_turnaround': dept_turnaround,
    }
    return render(request, 'analytics/dashboard.html', context)
