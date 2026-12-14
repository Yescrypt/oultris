from django.contrib import admin
from .models import BlogPost, BlogCategory, BlogLike, BlogRating


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'views_count', 'likes_count', 'is_featured', 'is_active', 'created_at']
    list_filter = ['category', 'is_featured', 'is_active']
    search_fields = ['title', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'is_active']

    fieldsets = (
        ('Asosiy', {'fields': ('title', 'slug', 'category', 'image')}),
        ('Kontent', {'fields': ('short_description', 'content')}),
        ('Boshqaruv', {'fields': ('is_featured', 'is_active')}),
        ('Statistika', {'fields': ('views_count', 'likes_count'), 'classes': ('collapse',)}),
    )
    readonly_fields = ['views_count', 'likes_count', 'created_at', 'updated_at']