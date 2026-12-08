from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from approvals.models import Application, ApprovalType
from departments.models import Department
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview


class TurnaroundTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='adm', password='Testpass123!', role=User.Roles.ADMIN, email='adm@x.com')
        self.user = User.objects.create_user(username='ind', password='Testpass123!', role=User.Roles.INDUSTRIALIST, email='ind@x.com')
        self.dept_env = Department.objects.create(name='Environment', code='ENV')
        self.dept_fire = Department.objects.create(name='Fire', code='FIRE')
        self.unit = IndustrialUnit.objects.create(
            owner=self.user, name='Unit A', business_type='Pvt', industry_category='Auto', registered_address='Addr',
            state='MH', district='Pune', pincode='411001', investment_amount=100000, number_of_employees=10,
            contact_person='A', contact_phone='1', contact_email='a@a.com'
        )
        self.approval = ApprovalType.objects.create(
            name='NOC', department=self.dept_env, description='d', estimated_processing_days=10
        )

    def make_decided(self, days):
        created = timezone.now() - timedelta(days=days)
        return Application.objects.create(
            applicant=self.user,
            industrial_unit=self.unit,
            approval_type=self.approval,
            status=Application.Status.APPROVED,
            submitted_at=created,
            decided_at=created + timedelta(days=days),
        )

    def test_turnaround_reports_median_and_average(self):
        durations = [2, 4, 10]
        for days in durations:
            app = self.make_decided(days)
            DepartmentalReview.objects.create(
                application=app, department=self.dept_env, status=DepartmentalReview.Status.APPROVED
            )
        self.client.force_login(self.admin)
        res = self.client.get(reverse('analytics:dashboard'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.context['turnaround']['count'], 3)
        self.assertEqual(res.context['turnaround']['median'], 4.0)
        self.assertEqual(res.context['turnaround']['average'], 5.3)

    def test_undecided_applications_are_excluded(self):
        Application.objects.create(
            applicant=self.user, industrial_unit=self.unit, approval_type=self.approval,
            status=Application.Status.UNDER_REVIEW, submitted_at=timezone.now() - timedelta(days=5),
        )
        self.client.force_login(self.admin)
        res = self.client.get(reverse('analytics:dashboard'))
        self.assertEqual(res.context['turnaround']['count'], 0)
        self.assertIsNone(res.context['turnaround']['median'])
        self.assertEqual(res.context['dept_turnaround'], [])

    def test_per_department_turnaround(self):
        app = self.make_decided(6)
        DepartmentalReview.objects.create(application=app, department=self.dept_env, status=DepartmentalReview.Status.APPROVED)
        DepartmentalReview.objects.create(application=app, department=self.dept_fire, status=DepartmentalReview.Status.APPROVED)
        self.client.force_login(self.admin)
        res = self.client.get(reverse('analytics:dashboard'))
        by_dept = {row['department']: row for row in res.context['dept_turnaround']}
        self.assertEqual(set(by_dept), {'Environment', 'Fire'})
        self.assertEqual(by_dept['Environment']['count'], 1)
        self.assertEqual(by_dept['Environment']['median'], 6.0)
        self.assertEqual(by_dept['Fire']['average'], 6.0)
