from django import forms
from accounts.models import User
from approvals.models import Application
from industries.models import IndustrialUnit
from .models import Inspection


class InspectionReportForm(forms.ModelForm):
    checklist_items = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'One item per line. Use "| no" for non-compliant, e.g. Fire extinguisher present | yes'}))

    class Meta:
        model = Inspection
        fields = ('status', 'completed_date', 'findings', 'remarks', 'recommendation')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'completed_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'findings': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recommendation': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get('status')
        if status == Inspection.Status.COMPLETED:
            if not cleaned.get('findings'):
                self.add_error('findings', 'Findings are required when completing inspection.')
            if not cleaned.get('recommendation'):
                self.add_error('recommendation', 'Recommendation is required when completing inspection.')
        return cleaned


class InspectionScheduleForm(forms.ModelForm):
    class Meta:
        model = Inspection
        fields = ('industrial_unit', 'application', 'inspector', 'scheduled_date', 'inspection_type', 'remarks')
        widgets = {
            'industrial_unit': forms.Select(attrs={'class': 'form-select'}),
            'application': forms.Select(attrs={'class': 'form-select'}),
            'inspector': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'inspection_type': forms.Select(attrs={'class': 'form-select'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['industrial_unit'].queryset = IndustrialUnit.objects.filter(status='active').order_by('name')
        self.fields['application'].queryset = Application.objects.exclude(status=Application.Status.DRAFT).select_related('industrial_unit').order_by('-created_at')
        self.fields['application'].required = False
        self.fields['inspector'].queryset = User.objects.filter(role=User.Roles.INSPECTOR, is_active=True).order_by('username')
        self.fields['inspector'].required = True
