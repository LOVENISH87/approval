from django.urls import path

from . import views

app_name = 'approvals'

urlpatterns = [
    path('catalogue/', views.catalogue, name='catalogue'),
    path('my/', views.my_applications, name='my_applications'),
    path('<int:pk>/', views.detail, name='detail'),
    path('officer/assigned/', views.officer_assigned, name='officer_assigned'),
    path('officer/review/<int:pk>/', views.officer_review, name='officer_review'),
    path('admin/catalogue/', views.admin_catalogue, name='admin_catalogue'),
]
