from rest_framework import generics
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Project, Category
from .serializers import ProjectListSerializer, ProjectDetailSerializer, CategorySerializer


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProjectListView(generics.ListAPIView):
    serializer_class = ProjectListSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category__slug']
    search_fields = ['title', 'short_description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Project.objects.filter(is_active=True).select_related('category')


class FeaturedProjectListView(generics.ListAPIView):
    serializer_class = ProjectListSerializer
    pagination_class = None

    def get_queryset(self):
        return Project.objects.filter(
            is_active=True, is_featured=True
        ).select_related('category').order_by('-created_at')[:10]


class ProjectDetailView(generics.RetrieveAPIView):
    serializer_class = ProjectDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Project.objects.filter(is_active=True).select_related('category')
