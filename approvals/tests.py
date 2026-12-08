from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from departments.models import Department
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview
from .models import Application, ApplicationDocument, ApprovalType


class WorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ind', password='Testpass123!', role=User.Roles.INDUSTRIALIST, email='ind@x.com')
        self.officer = User.objects.create_user(username='off', password='Testpass123!', role=User.Roles.OFFICER, email='off@x.com')
        self.dept_env = Department.objects.create(name='Environment', code='ENV')
        self.dept_fire = Department.objects.create(name='Fire', code='FIRE')
        self.officer.profile.department = self.dept_env
        self.officer.profile.save()
        self.unit = IndustrialUnit.objects.create(
            owner=self.user, name='Unit A', business_type='Pvt', industry_category='Auto', registered_address='Addr',
            state='MH', district='Pune', pincode='411001', investment_amount=100000, number_of_employees=10,
            contact_person='A', contact_phone='1', contact_email='a@a.com'
        )
        self.approval = ApprovalType.objects.create(name='NOC', department=self.dept_env, description='d', application_fee=100, estimated_processing_days=10)
        self.approval.workflow_departments.set([self.dept_env, self.dept_fire])

    def test_submit_creates_departmental_reviews(self):
        self.client.force_login(self.user)
        session = self.client.session
        app = Application.objects.create(applicant=self.user, industrial_unit=self.unit, approval_type=self.approval, status=Application.Status.DRAFT, form_data={'project_description':'x','proposed_activity':'y'})
        session['application_draft_id'] = app.pk
        session.save()
        res = self.client.post('/approvals/apply/?step=4', follow=False, HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.UNDER_REVIEW)
        self.assertEqual(app.departmental_reviews.count(), 2)
        expected_due = timezone.now().date() + timedelta(days=self.approval.estimated_processing_days)
        self.assertEqual({r.due_date for r in app.departmental_reviews.all()}, {expected_due})

    def test_document_upload_sanitizes_invalid_filename(self):
        self.client.force_login(self.user)
        app = Application.objects.create(
            applicant=self.user,
            industrial_unit=self.unit,
            approval_type=self.approval,
            status=Application.Status.DRAFT,
        )
        session = self.client.session
        session['application_draft_id'] = app.pk
        session.save()

        upload = SimpleUploadedFile('`', b'document contents', content_type='application/octet-stream')
        response = self.client.post(
            '/approvals/apply/?step=3',
            {'document_name': ['Identity proof'], 'document_file_0': upload},
            HTTP_HOST='localhost',
        )

        self.assertEqual(response.status_code, 302)
        document = ApplicationDocument.objects.get(application=app)
        self.assertEqual(document.document_name, 'Identity proof')
        self.assertTrue(document.file.name)
        self.assertNotIn('`', document.file.name)

    def test_officer_review_recomputes(self):
        app = Application.objects.create(applicant=self.user, industrial_unit=self.unit, approval_type=self.approval, status=Application.Status.UNDER_REVIEW, form_data={'project_description':'x'})
        r1 = DepartmentalReview.objects.create(application=app, department=self.dept_env, status=DepartmentalReview.Status.PENDING)
        r2 = DepartmentalReview.objects.create(application=app, department=self.dept_fire, status=DepartmentalReview.Status.APPROVED)
        self.client.force_login(self.officer)
        res = self.client.post(reverse('approvals:officer_review', args=[r1.pk]), {'action':'approved','remarks':'ok'}, HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.APPROVED)

        # Finalized applications cannot be mutated afterwards
        res2 = self.client.post(reverse('approvals:officer_review', args=[r1.pk]), {'action':'rejected','remarks':'reversing'}, HTTP_HOST='localhost')
        self.assertEqual(res2.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.APPROVED)

    def test_invalid_wizard_step_redirects_cleanly(self):
        self.client.force_login(self.user)
        res = self.client.get('/approvals/apply/?step=abc', HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)

    def test_submit_notifies_department_officers(self):
        from notifications.models import Notification
        self.client.force_login(self.user)
        app = Application.objects.create(
            applicant=self.user, industrial_unit=self.unit, approval_type=self.approval,
            status=Application.Status.DRAFT, form_data={'project_description': 'x', 'proposed_activity': 'y'}
        )
        session = self.client.session
        session['application_draft_id'] = app.pk
        session.save()
        self.client.post('/approvals/apply/?step=4', HTTP_HOST='localhost')
        self.assertTrue(Notification.objects.filter(recipient=self.officer).exists())

    def test_officer_can_schedule_site_inspection_and_inspector_report_notifies_applicant(self):
        from inspections.models import Inspection
        from notifications.models import Notification
        inspector = User.objects.create_user(username='insp', password='Testpass123!', role=User.Roles.INSPECTOR, email='insp@x.com')
        app = Application.objects.create(
            applicant=self.user, industrial_unit=self.unit, approval_type=self.approval,
            status=Application.Status.UNDER_REVIEW, form_data={'project_description': 'x'}
        )
        rev = DepartmentalReview.objects.create(application=app, department=self.dept_env, status=DepartmentalReview.Status.PENDING)

        self.client.force_login(self.officer)
        res = self.client.post(reverse('approvals:officer_review', args=[rev.pk]), {
            'action': 'under_review',
            'remarks': 'Verify safety on-site',
            'schedule_inspection': 'on',
            'inspector': inspector.pk,
            'scheduled_date': (timezone.now().date() + timedelta(days=2)).isoformat(),
        }, HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)
        insp = Inspection.objects.get(application=app)
        self.assertEqual(insp.inspector, inspector)
        self.assertTrue(Notification.objects.filter(recipient=inspector).exists())

        self.client.force_login(inspector)
        res2 = self.client.post(reverse('inspections:detail', args=[insp.pk]), {
            'status': Inspection.Status.COMPLETED,
            'checklist_items': 'Extinguishers ok | yes',
            'findings': 'Site verified compliant.',
            'recommendation': Inspection.Recommendation.COMPLIANT,
        }, HTTP_HOST='localhost')
        self.assertEqual(res2.status_code, 302)
        self.assertTrue(app.history.filter(action__startswith='Inspection Completed').exists())
        self.assertTrue(Notification.objects.filter(recipient=self.user, title__startswith='Inspection update').exists())
