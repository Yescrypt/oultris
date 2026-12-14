from django.contrib import admin
from .models import Comment, CommentWarning


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'text_short', 'content_type', 'object_id', 'is_active', 'created_at']
    list_filter = ['is_active', 'content_type']
    search_fields = ['text', 'user__email']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']

    def text_short(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_short.short_description = 'Izoh'

    actions = ['activate_comments', 'deactivate_comments']

    @admin.action(description='Faollashtirish')
    def activate_comments(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description='O\'chirish')
    def deactivate_comments(self, request, queryset):
        queryset.update(is_active=False)


@admin.register(CommentWarning)
class CommentWarningAdmin(admin.ModelAdmin):
    list_display = ['user', 'reason', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'reason']
    readonly_fields = ['created_at']