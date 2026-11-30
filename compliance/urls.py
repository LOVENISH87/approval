from django.urls import path

from . import views

app_name = 'compliance'

urlpatterns = [
    path('my/', views.my_compliance, name='my_compliance'),
    path('admin/rules/', views.admin_rules, name='admin_rules'),
]
