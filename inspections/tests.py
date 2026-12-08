from datetime import date, timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from industries.models import IndustrialUnit
from notifications.models import Notification
from .models import Inspection


class InspectionTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='adm', password='Testpass123!', role=User.Roles.ADMIN, email='adm@x.com')
        self.inspector = User.objects.create_user(username='insp', password='Testpass123!', role=User.Roles.INSPECTOR, email='insp@x.com')
        self.ind = User.objects.create_user(username='ind', password='Testpass123!', role=User.Roles.INDUSTRIALIST, email='ind@x.com')
        self.unit = IndustrialUnit.objects.create(
            owner=self.ind, name='Unit A', business_type='Pvt', industry_category='Auto', registered_address='Addr',
            state='MH', district='Pune', pincode='411001', investment_amount=100000, number_of_employees=10,
            contact_person='A', contact_phone='1', contact_email='a@a.com',
        )

    def test_admin_can_schedule_inspection_and_inspector_cannot_access_manage(self):
        url = reverse('inspections:admin_list')
        self.client.force_login(self.inspector)
        self.assertEqual(self.client.get(url).status_code, 302)

        self.client.force_login(self.admin)
        res = self.client.post(url, {
            'industrial_unit': self.unit.pk,
            'inspector': self.inspector.pk,
            'scheduled_date': (date.today() + timedelta(days=5)).isoformat(),
            'inspection_type': Inspection.Type.ROUTINE,
            'remarks': 'Check safety exits',
        })
        self.assertEqual(res.status_code, 302)
        self.assertEqual(Inspection.objects.count(), 1)
        self.assertTrue(Notification.objects.filter(recipient=self.inspector).exists())

    def test_inspector_rejects_non_image_photo_and_allows_clearing_checklist(self):
        insp = Inspection.objects.create(
            industrial_unit=self.unit,
            inspector=self.inspector,
            scheduled_date=date.today(),
            checklist=[{'item': 'Old item', 'compliant': True}],
        )
        self.client.force_login(self.inspector)
        url = reverse('inspections:detail', args=[insp.pk])
        bad_file = SimpleUploadedFile('notes.txt', b'not an image', content_type='text/plain')
        res = self.client.post(url, {'status': Inspection.Status.IN_PROGRESS, 'checklist_items': '', 'photos': bad_file})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(insp.photos.count(), 0)

        res2 = self.client.post(url, {'status': Inspection.Status.IN_PROGRESS, 'checklist_items': ''})
        self.assertEqual(res2.status_code, 302)
        insp.refresh_from_db()
        self.assertEqual(insp.checklist, [])

    def test_inspector_report_auto_promotes_scheduled_to_completed(self):
        insp = Inspection.objects.create(
            industrial_unit=self.unit,
            inspector=self.inspector,
            scheduled_date=date.today(),
            status=Inspection.Status.SCHEDULED,
        )
        self.client.force_login(self.inspector)
        res = self.client.post(reverse('inspections:detail', args=[insp.pk]), {
            'status': Inspection.Status.SCHEDULED,
            'findings': 'Safety exits verified.',
            'recommendation': Inspection.Recommendation.COMPLIANT,
        })
        self.assertEqual(res.status_code, 302)
        insp.refresh_from_db()
        self.assertEqual(insp.status, Inspection.Status.COMPLETED)
        self.assertIsNotNone(insp.completed_date)

        # Completed inspections cannot be modified afterwards
        res2 = self.client.post(reverse('inspections:detail', args=[insp.pk]), {
            'status': Inspection.Status.SCHEDULED,
            'findings': 'Overwritten findings',
            'recommendation': Inspection.Recommendation.NON_COMPLIANT,
        })
        self.assertEqual(res2.status_code, 302)
        insp.refresh_from_db()
        self.assertEqual(insp.status, Inspection.Status.COMPLETED)
        self.assertEqual(insp.findings, 'Safety exits verified.')
