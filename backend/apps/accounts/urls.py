"""
YESCRYPT — Accounts URL routing (YANGILANGAN)
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    ProfileView,
    ForgotPasswordView,
    ResetPasswordView,
    VerifyEmailView,
    ResendVerificationView,
)

urlpatterns = [
    # Auth
    path('register/',              RegisterView.as_view(),           name='register'),
    path('login/',                 LoginView.as_view(),              name='login'),
    path('logout/',                LogoutView.as_view(),             name='logout'),
    path('token/refresh/',         TokenRefreshView.as_view(),       name='token_refresh'),

    # Email tasdiqlash
    path('verify-email/',          VerifyEmailView.as_view(),        name='verify_email'),
    path('resend-verification/',   ResendVerificationView.as_view(), name='resend_verification'),

    # Parol tiklash
    path('forgot-password/',       ForgotPasswordView.as_view(),     name='forgot_password'),
    path('reset-password/',        ResetPasswordView.as_view(),      name='reset_password'),

    # Profil
    path('profile/',               ProfileView.as_view(),            name='profile'),
]