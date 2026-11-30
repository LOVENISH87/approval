from django.urls import path

from . import views

app_name = 'departments'

urlpatterns = [
    path('', views.list_view, name='list'),
]
