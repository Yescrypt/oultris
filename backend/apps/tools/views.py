from rest_framework import generics
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Tool, ToolCategory
from .serializers import ToolListSerializer, ToolDetailSerializer, ToolCategorySerializer


class ToolCategoryListView(generics.ListAPIView):
    queryset = ToolCategory.objects.all()
    serializer_class = ToolCategorySerializer
    pagination_class = None


class FeaturedToolListView(generics.ListAPIView):
    serializer_class = ToolListSerializer
    pagination_class = None

    def get_queryset(self):
        return Tool.objects.filter(
            is_active=True, is_featured=True
        ).select_related('category').order_by('-created_at')[:10]


class ToolListView(generics.ListAPIView):
    serializer_class = ToolListSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category__slug']
    search_fields = ['title', 'short_description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Tool.objects.filter(is_active=True).select_related('category')


class ToolDetailView(generics.RetrieveAPIView):
    serializer_class = ToolDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Tool.objects.filter(is_active=True).select_related('category')
