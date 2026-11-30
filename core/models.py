from django.db import models
from django.contrib.auth.models import User


class IndustryProfile(models.Model):
    """A company profile owned by one built-in Django user."""

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='industries')
    company_name = models.CharField(max_length=150)
    sector = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class ApprovalAndCompliance(models.Model):
    """An approval or compliance item that belongs to an industry profile."""

    APPROVAL = 'APPROVAL'
    COMPLIANCE = 'COMPLIANCE'
    REQUEST_TYPES = [
        (APPROVAL, 'Approval'),
        (COMPLIANCE, 'Compliance'),
    ]
    PENDING = 'PENDING'
    APPROVED = 'APPROVED'
    ACTION_REQUIRED = 'ACTION_REQUIRED'
    STATUSES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (ACTION_REQUIRED, 'Action required'),
    ]

    industry = models.ForeignKey(
        IndustryProfile, on_delete=models.CASCADE, related_name='approval_items'
    )
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    title = models.CharField(max_length=150)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUSES, default=PENDING)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return self.title


class SupportServiceRequest(models.Model):
    """A government support service request for an industry profile."""

    APPLIED = 'APPLIED'
    UNDER_REVIEW = 'UNDER_REVIEW'
    SANCTIONED = 'SANCTIONED'
    STATUSES = [
        (APPLIED, 'Applied'),
        (UNDER_REVIEW, 'Under review'),
        (SANCTIONED, 'Sanctioned'),
    ]

    industry = models.ForeignKey(
        IndustryProfile, on_delete=models.CASCADE, related_name='support_requests'
    )
    scheme_name = models.CharField(max_length=150)
    applied_on = models.DateField()
    status = models.CharField(max_length=20, choices=STATUSES, default=APPLIED)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.scheme_name
