"""
YESCRYPT — Core admin paneli
==============================
SiteSettings, SocialLink, FAQ, SiteStats
admin paneldan boshqariladi.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import SiteSettings, SocialLink, FAQ, SiteStats


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """
    Sayt sozlamalari.
    Faqat bitta yozuv — o'chirish va qo'shish tugmalari yashirilgan.
    """

    fieldsets = (
        ('Sayt asosiy ma\'lumotlari', {
            'fields': ('site_name', 'site_tagline'),
        }),
        ('Hero section', {
            'fields': ('hero_title', 'hero_subtitle'),
            'description': 'Home sahifaning yuqori qismi'
        }),
        ('CTA tugma (Bog\'lanish)', {
            'fields': ('cta_text', 'cta_url'),
            'description': 'Home sahifadagi "Bog\'lanish" tugmasi'
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',),
        }),
        ('Footer', {
            'fields': ('footer_text', 'copyright_text'),
        }),
    )

    readonly_fields = ['updated_at']

    # Singleton — qo'shish va o'chirishni yashirish
    def has_add_permission(self, request):
        """Allaqachon bor bo'lsa, yangi qo'shib bo'lmaydi"""
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """O'chirib bo'lmaydi"""
        return False


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ['platform', 'url_preview', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    list_filter = ['platform', 'is_active']

    @admin.display(description='URL (qisqa)')
    def url_preview(self, obj):
        """URL ni qisqacha ko'rsatish"""
        return obj.url[:40] + '...' if len(obj.url) > 40 else obj.url


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question_short', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    list_filter = ['is_active']
    search_fields = ['question', 'answer']

    @admin.display(description='Savol')
    def question_short(self, obj):
        return obj.question[:70] + '...' if len(obj.question) > 70 else obj.question


@admin.register(SiteStats)
class SiteStatsAdmin(admin.ModelAdmin):
    """
    Sayt statistikasi.
    "Yangilash" tugmasi bilan barcha raqamlar qayta hisoblanadi.
    """

    readonly_fields = [
        'total_projects', 'total_tools',
        'total_blog_posts', 'total_users',
        'total_views', 'updated_at'
    ]

    # O'chirish va qo'shish yo'q
    def has_add_permission(self, request):
        return not SiteStats.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    # Admin action — statistikani yangilash
    actions = ['refresh_stats']

    @admin.action(description='Statistikani qayta hisoblash')
    def refresh_stats(self, request, queryset):
        for obj in queryset:
            obj.refresh()
        self.message_user(request, 'Statistika yangilandi!')