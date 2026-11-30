from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Show the public portal overview.
    path('register/', views.register, name='register'),  # Create a portal account.
    path('login/', views.user_login, name='login'),  # Sign in to the portal.
    path('logout/', views.user_logout, name='logout'),  # Sign out of the portal.
    path('dashboard/', views.dashboard, name='dashboard'),  # Show the user's records.
    path('industry/add/', views.add_industry, name='industry_add'),  # Add a company profile.
    path('approval/add/', views.add_approval, name='approval_add'),  # Add an approval/compliance item.
    path('support/add/', views.add_support_request, name='support_add'),  # Request support service.
    path(
        'approval/<int:pk>/',
        views.approval_detail,
        name='approval_detail',
    ),  # Show one approval/compliance item.
    path('officer-login/', views.admin_login_view, name='admin_login'),  # Sign in as an officer.
    path('officer-dashboard/', views.admin_dashboard, name='admin_dashboard'),  # Show the officer dashboard.
    path(
        'officer-dashboard/company/<int:pk>/',
        views.admin_company_detail,
        name='admin_company_detail',
    ),  # Show and update one company's records.
]
