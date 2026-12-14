"""
YESCRYPT — Core serializers
=============================
SiteSettings, SocialLink, FAQ, SiteStats uchun serializer.
"""

from rest_framework import serializers
from .models import SiteSettings, SocialLink, FAQ, SiteStats


class SiteSettingsSerializer(serializers.ModelSerializer):
    """
    Sayt sozlamalari serializer.
    Frontend home sahifada hero, CTA, SEO uchun ishlatadi.
    """

    class Meta:
        model = SiteSettings
        fields = [
            'site_name', 'site_tagline',
            'hero_title', 'hero_subtitle',
            'cta_text', 'cta_url',
            'meta_title', 'meta_description',
            'footer_text', 'copyright_text',
        ]


class SocialLinkSerializer(serializers.ModelSerializer):
    """
    Social havolalar serializer.

    XAVFSIZLIK:
    url maydoni faqat autentifikatsiyalangan so'rovlarda keladi.
    Oddiy foydalanuvchi faqat platform va icon_class ko'radi.
    Frontend JavaScript onclick bilan ochadi (inspect da href yo'q).
    """

    platform_display = serializers.CharField(
        source='get_platform_display',
        read_only=True
    )

    class Meta:
        model = SocialLink
        fields = [
            'id', 'platform', 'platform_display',
            'url',         # ← bu frontend da href emas, JS ga uzatiladi
            'icon_class',
        ]


class FAQSerializer(serializers.ModelSerializer):
    """FAQ serializer — savol va javob"""

    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'order']


class SiteStatsSerializer(serializers.ModelSerializer):
    """Sayt statistikasi serializer"""

    class Meta:
        model = SiteStats
        fields = [
            'total_projects',
            'total_tools',
            'total_blog_posts',
            'total_users',
            'total_views',
            'updated_at',
        ]