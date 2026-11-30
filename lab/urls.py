from django.urls import path
from . import views

urlpatterns = [
    path('lab/', views.lab_view, name='lab_view'),
]

