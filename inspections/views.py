from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import admin_required, inspector_required
from approvals.models import ApplicationHistory
from approvals.views import _safe_upload_name
from audit.utils import log_action
from notifications.utils import notify
from .forms import InspectionReportForm, InspectionScheduleForm
from .models import Inspection, InspectionPhoto


@inspector_required
def list_view(request):
    qs = Inspection.objects.filter(inspector=request.user).select_related('industrial_unit', 'application')
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
    return render(request, 'inspections/list.html', {'inspections': qs, 'status': status, 'statuses': Inspection.Status.choices})


@inspector_required
def detail(request, pk):
    inspection = get_object_or_404(
        Inspection.objects.select_related('industrial_unit', 'application', 'application__approval_type', 'inspector')
        .prefetch_related('application__documents', 'photos'),
        pk=pk, inspector=request.user
    )
    is_finalized = inspection.status in (Inspection.Status.COMPLETED, Inspection.Status.CANCELLED)
    if request.method == 'POST':
        if is_finalized:
            messages.error(request, f'Inspection {inspection.inspection_number} is already {inspection.get_status_display().lower()} and cannot be modified.')
            return redirect('inspections:detail', pk=inspection.pk)
        form = InspectionReportForm(request.POST, instance=inspection)
        image_validator = forms.ImageField()
        validated_photos = []
        photo_errors = []
        for f in request.FILES.getlist('photos'):
            try:
                validated = image_validator.clean(f)
                validated.name = _safe_upload_name(validated.name)
                validated_photos.append(validated)
            except ValidationError as exc:
                photo_errors.extend(exc.messages)
        if photo_errors:
            form.add_error(None, f'Invalid evidence photo upload: {" ".join(photo_errors)}')
        if form.is_valid() and not photo_errors:
            obj = form.save(commit=False)
            raw = form.cleaned_data.get('checklist_items', '')
            checklist = []
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                if '|' in line:
                    item, val = [p.strip() for p in line.split('|', 1)]
                    compliant = val.lower() not in ('no', 'false', '0', 'non-compliant')
                else:
                    item, compliant = line, True
                checklist.append({'item': item, 'compliant': compliant})
            obj.checklist = checklist
            if obj.status == Inspection.Status.SCHEDULED:
                if obj.findings and obj.recommendation:
                    obj.status = Inspection.Status.COMPLETED
                elif obj.findings or validated_photos:
                    obj.status = Inspection.Status.IN_PROGRESS
            if obj.status == Inspection.Status.COMPLETED and not obj.completed_date:
                obj.completed_date = timezone.now().date()
            obj.save()
            for f in validated_photos:
                InspectionPhoto.objects.create(inspection=obj, image=f)
            if obj.application:
                rec_label = obj.get_recommendation_display() or 'Updated'
                ApplicationHistory.objects.create(
                    application=obj.application,
                    action=f'Inspection {obj.get_status_display()}: {obj.inspection_number}',
                    description=f'Recommendation: {rec_label}. {obj.findings or ""}'.strip(),
                    actor=request.user,
                )
                notify(
                    obj.application.applicant,
                    f'Inspection update: {obj.application.application_number}',
                    f'Site inspection {obj.inspection_number} is {obj.get_status_display()} ({rec_label}).',
                    'info',
                    reverse('approvals:detail', args=[obj.application.pk]),
                )
            messages.success(request, 'Inspection report updated.')
            return redirect('inspections:detail', pk=obj.pk)
    else:
        initial = {'checklist_items': '\n'.join([f"{c.get('item','')} | {'yes' if c.get('compliant', True) else 'no'}" for c in inspection.checklist])}
        form = InspectionReportForm(instance=inspection, initial=initial)
    return render(request, 'inspections/detail.html', {'inspection': inspection, 'form': form, 'is_finalized': is_finalized})


@admin_required
def admin_list(request):
    inspections = Inspection.objects.select_related('industrial_unit', 'application', 'inspector').all()
    form = InspectionScheduleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save()
        log_action(request.user, 'Inspection scheduled', obj, f'{obj.inspection_number} assigned to {obj.inspector.username}.', request)
        notify(
            obj.inspector,
            f'New inspection assigned: {obj.inspection_number}',
            f'Site inspection for {obj.industrial_unit.name} scheduled on {obj.scheduled_date}.',
            'info',
            reverse('inspections:detail', args=[obj.pk]),
        )
        messages.success(request, f'Inspection {obj.inspection_number} scheduled.')
        return redirect('inspections:admin_list')
    return render(request, 'inspections/admin_list.html', {'inspections': inspections, 'form': form})
