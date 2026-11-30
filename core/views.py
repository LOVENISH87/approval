from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import (
    ApprovalAndComplianceForm,
    IndustryProfileForm,
    RegistrationForm,
    SupportServiceRequestForm,
)
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


def home(request):
    """Show a public overview and simple portal-wide record counts."""
    context = {
        'industry_count': IndustryProfile.objects.count(),
        'approval_count': ApprovalAndCompliance.objects.count(),
        'support_count': SupportServiceRequest.objects.count(),
    }
    return render(request, 'core/home.html', context)


def register(request):
    """Create an account and sign the new user in."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html', {'form': form})


def user_login(request):
    """Authenticate a submitted username and password."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password'],
        )
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        form.add_error(None, 'Unable to sign in with those details.')
    return render(request, 'core/login.html', {'form': form})


def user_logout(request):
    """Sign out on a CSRF-protected POST request."""
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('dashboard')


@login_required
def dashboard(request):
    """Show the signed-in user's records and demonstrate a session and cookie."""
    request.session['last_visited_section'] = 'dashboard'
    context = {
        'industries': IndustryProfile.objects.filter(owner=request.user),
        'approval_items': ApprovalAndCompliance.objects.filter(
            industry__owner=request.user
        ),
        'support_requests': SupportServiceRequest.objects.filter(
            industry__owner=request.user
        ),
        'last_section': request.session['last_visited_section'],
        'previous_cookie': request.COOKIES.get('portal_last_section', 'Not set yet'),
    }
    response = render(request, 'core/dashboard.html', context)
    response.set_cookie('portal_last_section', 'dashboard', max_age=60 * 60 * 24 * 30)
    return response


@login_required
def add_industry(request):
    """Save an industry profile for the current user, then redirect."""
    form = IndustryProfileForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        industry = form.save(commit=False)
        industry.owner = request.user
        industry.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {'form': form, 'title': 'Register an industry', 'button_text': 'Save profile'},
    )


@login_required
def add_approval(request):
    """Save a new approval or compliance item for the current user's industry."""
    form = ApprovalAndComplianceForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {
            'form': form,
            'title': 'Submit approval or compliance item',
            'button_text': 'Submit item',
        },
    )


@login_required
def add_support_request(request):
    """Save a support service application for the current user's industry."""
    form = SupportServiceRequestForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {
            'form': form,
            'title': 'Request a support service',
            'button_text': 'Submit request',
        },
    )


@login_required
def approval_detail(request, pk):
    """Show one approval/compliance item owned by the user or return 404."""
    item = get_object_or_404(
        ApprovalAndCompliance, pk=pk, industry__owner=request.user
    )
    return render(request, 'core/request_detail.html', {'item': item})


# Authenticate officers and allow only staff accounts into the portal.
def admin_login_view(request):
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password'),
        )
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid credentials or this account is not an officer.')
    return render(request, 'core/admin_login.html')


# Show all companies and portfolio-wide request counts to staff.
@login_required(login_url='admin_login')
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. This page is for officers only.')
        return redirect('home')

    companies = IndustryProfile.objects.all().order_by('-created_at')
    status = request.GET.get('status', '').strip()
    district = request.GET.get('district', '').strip()
    if status:
        companies = companies.filter(
            Q(approval_items__status=status) | Q(support_requests__status=status)
        ).distinct()
    if district:
        companies = companies.filter(district__icontains=district)

    context = {
        'companies': companies,
        'status_filter': status,
        'district_filter': district,
        'total_companies': IndustryProfile.objects.count(),
        'total_approval_items': ApprovalAndCompliance.objects.count(),
        'pending_items': ApprovalAndCompliance.objects.filter(
            status=ApprovalAndCompliance.PENDING
        ).count(),
        'support_request_count': SupportServiceRequest.objects.count(),
    }
    return render(request, 'core/admin_dashboard.html', context)


# Show one company's records and let staff update their statuses and notes.
@login_required(login_url='admin_login')
def admin_company_detail(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. This page is for officers only.')
        return redirect('home')

    company = get_object_or_404(IndustryProfile, pk=pk)
    if request.method == 'POST':
        item_type = request.POST.get('item_type')
        status = request.POST.get('status')
        remarks = request.POST.get('remarks', '').strip()

        if item_type == 'approval':
            item = get_object_or_404(
                ApprovalAndCompliance, pk=request.POST.get('item_id'), industry=company
            )
            valid_statuses = [choice[0] for choice in ApprovalAndCompliance.STATUSES]
            if status in valid_statuses:
                item.status = status
                item.remarks = remarks
                item.save()
                messages.success(request, 'Approval or compliance item updated.')
            else:
                messages.error(request, 'Choose a valid approval or compliance status.')
        elif item_type == 'support':
            item = get_object_or_404(
                SupportServiceRequest, pk=request.POST.get('item_id'), industry=company
            )
            valid_statuses = [choice[0] for choice in SupportServiceRequest.STATUSES]
            if status in valid_statuses:
                item.status = status
                item.notes = remarks
                item.save()
                messages.success(request, 'Support service request updated.')
            else:
                messages.error(request, 'Choose a valid support service status.')
        else:
            messages.error(request, 'Choose a valid record to update.')
        return redirect('admin_company_detail', pk=company.pk)

    context = {
        'company': company,
        'approval_items': company.approval_items.all(),
        'support_requests': company.support_requests.all(),
        'approval_statuses': ApprovalAndCompliance.STATUSES,
        'support_statuses': SupportServiceRequest.STATUSES,
    }
    return render(request, 'core/admin_company_detail.html', context)
