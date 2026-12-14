"""YESCRYPT — Blog URL yo'naltiruvchi"""

from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.BlogCategoryListView.as_view()),
    path('featured/', views.FeaturedBlogListView.as_view()),  # Home swiper uchun
    path('', views.BlogListView.as_view()),
    path('<slug:slug>/', views.BlogDetailView.as_view()),
    path('<slug:slug>/like/', views.BlogLikeView.as_view()),
    path('<slug:slug>/rate/', views.BlogRatingView.as_view()),
]