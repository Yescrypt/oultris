"""
YESCRYPT — Tools Admin
========================
Puxta admin panel: list, filter, search, fieldsets, inline stats.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Tool, ToolCategory


@admin.register(ToolCategory)
class ToolCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'tools_count']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

    def tools_count(self, obj):
        count = obj.tools.filter(is_active=True).count()
        return format_html('<span style="color:#10b981;font-weight:bold">{}</span>', count)
    tools_count.short_description = 'Toollar soni'


@admin.register(Tool)
class ToolAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'category', 'views_count', 'likes_count',
        'is_featured', 'is_active', 'created_at', 'image_preview'
    ]
    list_filter = ['category', 'is_featured', 'is_active', 'created_at']
    search_fields = ['title', 'short_description', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'is_active']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']

    fieldsets = (
        ('📌 Asosiy ma\'lumot', {
            'fields': ('title', 'slug', 'category', 'image')
        }),
        ('📝 Tavsif', {
            'fields': ('short_description', 'description'),
            'description': 'short_description — card da ko\'rinadi (max 300 belgi). description — to\'liq HTML tavsif.'
        }),
        ('💻 Terminal buyruqlar', {
            'fields': ('install_command', 'usage_example'),
            'description': 'install_command — copy tugmasi bilan frontendda ko\'rinadi. usage_example — foydalanish misoli.'
        }),
        ('⚙️ Boshqaruv', {
            'fields': ('is_featured', 'is_active')
        }),
        ('📊 Statistika (o\'zgartirish mumkin emas)', {
            'fields': ('views_count', 'likes_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['views_count', 'likes_count', 'created_at', 'updated_at', 'image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:60px;height:40px;object-fit:cover;border-radius:6px;"/>',
                obj.image.url
            )
        return format_html('<span style="color:#6b7280">Rasm yo\'q</span>')
    image_preview.short_description = 'Rasm'