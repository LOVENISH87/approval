from django.contrib import admin
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


@admin.register(IndustryProfile)
class IndustryProfileAdmin(admin.ModelAdmin):
    """Show ownership and location when officers review company profiles."""

    list_display = ('company_name', 'owner', 'sector', 'district', 'created_at')
    list_filter = ('sector', 'district')


@admin.register(ApprovalAndCompliance)
class ApprovalAndComplianceAdmin(admin.ModelAdmin):
    """Let officers filter approval and compliance items by status."""

    list_display = ('title', 'industry', 'request_type', 'due_date', 'status')
    list_filter = ('request_type', 'status')


@admin.register(SupportServiceRequest)
class SupportServiceRequestAdmin(admin.ModelAdmin):
    """Let officers review and update government support service requests."""

    list_display = ('scheme_name', 'industry', 'applied_on', 'status')
    list_filter = ('status', 'scheme_name')
