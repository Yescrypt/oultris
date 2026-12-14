"""
YESCRYPT — Comments URL yo'naltiruvchi
========================================
Izohlar tizimi endpointlari.

Muhim:
- 'my-warnings/' va 'unblock/' — slug URL lardan OLDIN bo'lishi kerak!
  Aks holda Django 'my-warnings' ni UUID deb o'ylaydi va xato beradi.
"""

from django.urls import path
from . import views

urlpatterns = [
    # O'z ogohlantirishlari (login kerak)
    # GET /api/v1/comments/my-warnings/
    path('my-warnings/', views.MyWarningsView.as_view(), name='my-warnings'),

    # Foydalanuvchini blokdan chiqarish (faqat admin)
    # POST /api/v1/comments/unblock/<user_uuid>/
    path('unblock/<uuid:user_id>/', views.UnblockUserView.as_view(), name='unblock-user'),

    # Izohlar ro'yxati (filter: ?content_type=blog&object_id=uuid)
    # GET /api/v1/comments/
    path('', views.CommentListView.as_view(), name='comment-list'),

    # Yangi izoh yozish (login kerak)
    # POST /api/v1/comments/create/
    path('create/', views.CommentCreateView.as_view(), name='comment-create'),

    # Izohni o'chirish (o'zniki yoki admin)
    # DELETE /api/v1/comments/<uuid>/
    path('<uuid:pk>/', views.CommentDeleteView.as_view(), name='comment-delete'),

    # Ogohlantirish berish (faqat admin)
    # POST /api/v1/comments/<uuid>/warn/
    path('<uuid:pk>/warn/', views.GiveWarningView.as_view(), name='comment-warn'),
]