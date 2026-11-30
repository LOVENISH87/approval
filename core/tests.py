from datetime import date
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


class PortalTests(TestCase):
    """Check the main public, authentication, and model behaviors."""

    def setUp(self):
        self.user = User.objects.create_user(username='owner', password='simple-pass-123')
        self.industry = IndustryProfile.objects.create(
            owner=self.user,
            company_name='Example Works',
            sector='Manufacturing',
            district='Central',
        )

    def test_home_page_returns_success(self):
        """The public home page should be available without signing in."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_industry_related_records_are_created(self):
        """Approval and support records should link to their industry."""
        approval = ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Factory permit',
            due_date=date(2027, 1, 15),
        )
        support = SupportServiceRequest.objects.create(
            industry=self.industry,
            scheme_name='Small Industry Assistance',
            applied_on=date(2026, 11, 30),
        )
        self.assertEqual(approval.industry, self.industry)
        self.assertEqual(support.industry, self.industry)

    def test_dashboard_redirects_when_user_is_logged_out(self):
        """A private dashboard request should redirect to the login page."""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('dashboard')}"
        )

    def test_login_redirects_to_dashboard(self):
        """A valid login should redirect to the user's dashboard."""
        response = self.client.post(
            reverse('login'),
            {'username': 'owner', 'password': 'simple-pass-123'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_signed_in_pages_render(self):
        """The dashboard, entry forms, and approval detail should render for an owner."""
        approval = ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Factory permit',
            due_date=date(2027, 1, 15),
        )
        self.client.force_login(self.user)
        urls = [
            reverse('dashboard'),
            reverse('industry_add'),
            reverse('approval_add'),
            reverse('support_add'),
            reverse('approval_detail', args=[approval.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_non_staff_cannot_access_admin_dashboard(self):
        """A signed-in non-staff user should be sent back to the public home page."""
        self.client.force_login(self.user)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertRedirects(response, reverse('home'))

    def test_staff_can_access_admin_dashboard(self):
        """A staff user should be able to view the officer dashboard."""
        staff_user = User.objects.create_user(
            username='officer', password='simple-pass-123', is_staff=True
        )
        self.client.force_login(staff_user)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
