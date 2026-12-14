"""
YESCRYPT — Contact URL yo'naltiruvchi
"""

from django.urls import path
from . import views

urlpatterns = [
    # Xabar yuborish
    # POST /api/v1/contact/
    path('', views.ContactCreateView.as_view(), name='contact'),
]