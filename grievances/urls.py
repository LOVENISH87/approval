from django.urls import path

from . import views

app_name = 'grievances'

urlpatterns = [
    path('my/', views.my_grievances, name='my_grievances'),
    path('admin/', views.admin_list, name='admin_list'),
]
