"""YESCRYPT — Loyihalar URL yo'naltiruvchi"""

from django.urls import path
from . import views

urlpatterns = [
    # Kategoriyalar ro'yxati
    path('categories/', views.CategoryListView.as_view(), name='project-categories'),

    # Asosiy sahifadagi loyihalar (swiper uchun)
    path('featured/', views.FeaturedProjectListView.as_view(), name='project-featured'),

    # Barcha loyihalar ro'yxati (search, filter, pagination)
    path('', views.ProjectListView.as_view(), name='project-list'),

    # Loyiha detail (slug bo'yicha)
    path('<slug:slug>/', views.ProjectDetailView.as_view(), name='project-detail'),
]
