from django import forms

from industries.models import IndustrialUnit
from .models import ComplianceRecord, ComplianceRule


class ComplianceRecordForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['compliance_rule'].queryset = ComplianceRule.objects.filter(is_active=True)
        if user is not None:
            self.fields['industrial_unit'].queryset = IndustrialUnit.objects.filter(owner=user)

    class Meta:
        model = ComplianceRecord
        fields = ('industrial_unit', 'compliance_rule', 'due_date', 'expiry_date', 'certificate_number', 'remarks')
        widgets = {
            'compliance_rule': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'certificate_number': forms.TextInput(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ComplianceRuleForm(forms.ModelForm):
    class Meta:
        model = ComplianceRule
        fields = ('title', 'description', 'department', 'category', 'severity', 'is_active')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
