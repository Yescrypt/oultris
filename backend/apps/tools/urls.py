"""
YESCRYPT — Tools URL yo'naltiruvchi
=====================================
Security tools katalogi endpointlari.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Kategoriyalar ro'yxati (filter dropdown uchun)
    # GET /api/v1/tools/categories/
    path('categories/', views.ToolCategoryListView.as_view(), name='tool-categories'),

    # Home sahifadagi featured tools (swiper)
    # GET /api/v1/tools/featured/
    path('featured/', views.FeaturedToolListView.as_view(), name='tool-featured'),

    # Barcha tools (search, filter, pagination — 20 ta)
    # GET /api/v1/tools/
    path('', views.ToolListView.as_view(), name='tool-list'),

    # Bitta tool detail
    # GET /api/v1/tools/nmap/
    path('<slug:slug>/', views.ToolDetailView.as_view(), name='tool-detail'),
]
