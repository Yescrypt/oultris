"""
YESCRYPT — Blog views (API endpoint'lar)
=========================================
Barcha blog API endpointlari.

Endpointlar:
  GET  /api/v1/blog/categories/       → kategoriyalar ro'yxati
  GET  /api/v1/blog/featured/         → home sahifa swiper uchun
  GET  /api/v1/blog/                  → barcha postlar (search, filter, pagination)
  GET  /api/v1/blog/<slug>/           → bitta post detail (views++ faqat kuniga 1 marta)
  POST /api/v1/blog/<slug>/like/      → like toggle (login kerak)
  POST /api/v1/blog/<slug>/rate/      → reyting berish (login kerak)
"""

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import BlogPost, BlogCategory, BlogLike, BlogRating
from .serializers import BlogListSerializer, BlogDetailSerializer, BlogCategorySerializer
from apps.core.view_tracking_mixin import ViewTrackingMixin


class BlogCategoryListView(generics.ListAPIView):
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class FeaturedBlogListView(generics.ListAPIView):
    serializer_class = BlogListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        return BlogPost.objects.filter(
            is_active=True,
            is_featured=True
        ).select_related('category').order_by('-created_at')[:10]


class BlogListView(generics.ListAPIView):
    serializer_class = BlogListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category__slug']
    search_fields = ['title', 'short_description']
    ordering_fields = ['created_at', 'views_count', 'likes_count']
    ordering = ['-created_at']

    def get_queryset(self):
        return BlogPost.objects.filter(is_active=True).select_related('category')


class BlogDetailView(ViewTrackingMixin, generics.RetrieveAPIView):
    """
    Bitta blog post.
    GET /api/v1/blog/<slug>/

    Views: bitta user kuniga faqat 1 marta hisoblanadi (cookie orqali).
    """

    serializer_class = BlogDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    cookie_prefix = 'blog'   # cookie nomi: blog_viewed_<id>

    def get_queryset(self):
        return BlogPost.objects.filter(is_active=True).select_related('category')

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        is_new_view = self.track_view(request, instance)  # cookie yo'q bo'lsa +1

        serializer = self.get_serializer(instance, context={'request': request})
        response = Response(serializer.data)

        if is_new_view:
            self.set_view_cookie(response, instance)  # 24 soatlik cookie

        return response


class BlogLikeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        try:
            post = BlogPost.objects.get(slug=slug, is_active=True)
        except BlogPost.DoesNotExist:
            return Response({'error': 'Post topilmadi!'}, status=status.HTTP_404_NOT_FOUND)

        like, created = BlogLike.objects.get_or_create(post=post, user=request.user)

        if created:
            post.likes_count += 1
            post.save(update_fields=['likes_count'])
            return Response({'liked': True, 'likes_count': post.likes_count, 'message': "Like qo'shildi!"})
        else:
            like.delete()
            post.likes_count = max(0, post.likes_count - 1)
            post.save(update_fields=['likes_count'])
            return Response({'liked': False, 'likes_count': post.likes_count, 'message': 'Like olib tashlandi!'})


class BlogRatingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        try:
            post = BlogPost.objects.get(slug=slug, is_active=True)
        except BlogPost.DoesNotExist:
            return Response({'error': 'Post topilmadi!'}, status=status.HTTP_404_NOT_FOUND)

        score = request.data.get('score')
        try:
            score = int(score)
            if score not in range(1, 6):
                raise ValueError
        except (TypeError, ValueError):
            return Response({'error': "Baho 1 dan 5 gacha bo'lishi kerak!"}, status=status.HTTP_400_BAD_REQUEST)

        rating, created = BlogRating.objects.update_or_create(
            post=post, user=request.user, defaults={'score': score}
        )

        all_ratings = post.ratings.all()
        average = round(sum(r.score for r in all_ratings) / len(all_ratings), 1)

        return Response({'user_rating': rating.score, 'average_rating': average, 'message': 'Reyting saqlandi!'})