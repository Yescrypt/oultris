"""
YESCRYPT — Blog serializers
============================
BlogPost ro'yxat va detail uchun serializer.
Like, reyting, views statistikasi bilan.
"""

from rest_framework import serializers
from .models import BlogPost, BlogCategory, BlogLike, BlogRating


class BlogCategorySerializer(serializers.ModelSerializer):
    """Blog kategoriyasi — ro'yxatda filter uchun"""

    class Meta:
        model = BlogCategory
        fields = ['id', 'name', 'slug']


class BlogListSerializer(serializers.ModelSerializer):
    """
    Blog postlar ro'yxati uchun (card ko'rinishi).
    Og'ir bo'lmasin — content maydoni kiritilmagan.
    """

    category = BlogCategorySerializer(read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'short_description',
            'category', 'image',
            'views_count', 'likes_count', 'average_rating',
            'created_at',
        ]

    def get_average_rating(self, obj):
        """O'rtacha reyting. Rating bo'lmasa 0 qaytaradi."""
        ratings = obj.ratings.all()
        if not ratings:
            return 0
        return round(sum(r.score for r in ratings) / len(ratings), 1)


class BlogDetailSerializer(serializers.ModelSerializer):
    """
    Blog post detail sahifasi uchun (to'liq ma'lumot).
    Rich text content, user like/rating holati bilan.
    """

    category = BlogCategorySerializer(read_only=True)
    average_rating = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    user_liked = serializers.SerializerMethodField()
    user_rating = serializers.SerializerMethodField()

    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'short_description', 'content',
            'category', 'image',
            'views_count', 'likes_count', 'average_rating', 'comments_count',
            'user_liked', 'user_rating',
            # SEO
            'meta_title', 'meta_description',
            'created_at', 'updated_at',
        ]

    def get_average_rating(self, obj):
        ratings = obj.ratings.all()
        if not ratings:
            return 0
        return round(sum(r.score for r in ratings) / len(ratings), 1)

    def get_comments_count(self, obj):
        """Faol izohlar soni (o'chirilganlar kiritilmaydi)"""
        # comments app dan keladi (generic relation)
        from apps.comments.models import Comment
        return Comment.objects.filter(
            content_type='blog',
            object_id=obj.id,
            is_active=True,
            parent=None  # faqat asosiy izohlar
        ).count()

    def get_user_liked(self, obj):
        """Joriy foydalanuvchi like bosganmi?"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_user_rating(self, obj):
        """Joriy foydalanuvchi bergan reyting"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            rating = obj.ratings.filter(user=request.user).first()
            return rating.score if rating else None
        return None