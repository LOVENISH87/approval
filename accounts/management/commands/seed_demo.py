from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User, UserProfile
from departments.models import Department


DEMO_USERS = [
    {
        'username': 'industrialist',
        'email': 'industrialist@demo.local',
        'first_name': 'Rahul',
        'last_name': 'Sharma',
        'role': User.Roles.INDUSTRIALIST,
        'phone': '+91-9876543210',
    },
    {
        'username': 'officer',
        'email': 'officer@demo.local',
        'first_name': 'Pooja',
        'last_name': 'Desai',
        'role': User.Roles.OFFICER,
        'phone': '+91-9876543211',
        'department_code': 'ENV',
        'employee_id': 'GOV-ENV-001',
        'designation': 'Environmental Officer',
    },
    {
        'username': 'inspector',
        'email': 'inspector@demo.local',
        'first_name': 'Amit',
        'last_name': 'Patel',
        'role': User.Roles.INSPECTOR,
        'phone': '+91-9876543212',
        'department_code': 'INSP',
        'employee_id': 'GOV-INSP-001',
        'designation': 'Field Inspector',
    },
    {
        'username': 'admin',
        'email': 'admin@demo.local',
        'first_name': 'Sonia',
        'last_name': 'Iyer',
        'role': User.Roles.ADMIN,
        'phone': '+91-9876543213',
        'employee_id': 'GOV-ADM-001',
        'designation': 'System Administrator',
    },
]

DEPARTMENTS = [
    {'name': 'Environment Department', 'code': 'ENV', 'description': 'Environmental clearances and pollution control.'},
    {'name': 'Fire and Safety Department', 'code': 'FIRE', 'description': 'Fire safety NOCs and inspections.'},
    {'name': 'Land and Planning Department', 'code': 'LAND', 'description': 'Land use permissions and building plan approvals.'},
    {'name': 'Labour Department', 'code': 'LAB', 'description': 'Labour registrations and workforce compliance.'},
    {'name': 'Inspection Wing', 'code': 'INSP', 'description': 'Field inspections and site verification.'},
]


class Command(BaseCommand):
    help = 'Seed demo users, departments, and role groups.'

    @transaction.atomic
    def handle(self, *args, **options):
        self._create_groups()
        departments = self._create_departments()
        self._create_users(departments)
        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
        self.stdout.write('Demo password for all accounts: Demo@12345')

    def _create_groups(self):
        for role, _label in User.Roles.choices:
            Group.objects.get_or_create(name=role)
        self.stdout.write('Role groups ensured.')

    def _create_departments(self):
        result = {}
        for dept in DEPARTMENTS:
            obj, _ = Department.objects.update_or_create(code=dept['code'], defaults=dept)
            result[obj.code] = obj
        self.stdout.write(f'{len(result)} departments ensured.')
        return result

    def _create_users(self, departments):
        password = 'Demo@12345'
        for raw in DEMO_USERS:
            data = dict(raw)
            dept_code = data.pop('department_code', None)
            employee_id = data.pop('employee_id', '')
            designation = data.pop('designation', '')
            username = data['username']
            user, created = User.objects.get_or_create(username=username, defaults=data)
            if created:
                user.set_password(password)
            # ensure fields up to date
            user.email = data['email']
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.role = data['role']
            user.phone = data.get('phone', '')
            user.email_verified = True
            user.is_active = True
            if user.role == User.Roles.ADMIN:
                user.is_staff = True
                user.is_superuser = True
            user.save()

            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.employee_id = employee_id
            profile.designation = designation
            if dept_code and dept_code in departments:
                profile.department = departments[dept_code]
            profile.save()

            group = Group.objects.get(name=user.role)
            user.groups.add(group)

            status = 'Created' if created else 'Updated'
            self.stdout.write(f'{status} {user.role} user: {username}')
