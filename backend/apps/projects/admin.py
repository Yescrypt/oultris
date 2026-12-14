from django.contrib import admin
from django.utils.html import format_html
from .models import Project, Category, ProjectLike, ProjectRating


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'views_count', 'likes_count', 'is_featured', 'is_active', 'created_at']
    list_filter = ['category', 'is_featured', 'is_active']
    search_fields = ['title', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'is_active']

    fieldsets = (
        ('📋 Asosiy', {
            'fields': ('title', 'slug', 'category', 'image'),
        }),
        ('📝 Tavsif', {
            'fields': ('short_description', 'description'),
        }),
        ('⚙️ O\'rnatish va Ishlatish', {
            'fields': ('install_command', 'usage'),
            'description': 'Loyihani o\'rnatish va ishlatish bo\'yicha ko\'rsatmalar',
        }),
        ('🔗 Havolalar', {
            'fields': ('github_url', 'demo_url'),
        }),
        ('🎛️ Boshqaruv', {
            'fields': ('is_featured', 'is_active'),
        }),
        ('📊 Statistika', {
            'fields': ('views_count', 'likes_count', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ['views_count', 'likes_count', 'created_at', 'updated_at']

    class Media:
        css = {
            'all': ('admin/css/project_admin.css',)
        }


@admin.register(ProjectRating)
class ProjectRatingAdmin(admin.ModelAdmin):
    list_display = ['project', 'user', 'score', 'created_at']
    readonly_fields = ['created_at']