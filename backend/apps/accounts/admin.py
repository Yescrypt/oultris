from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'first_name', 'last_name', 'role', 'warning_count', 'is_comment_blocked', 'is_active', 'created_at']
    search_fields = ['email', 'first_name', 'last_name']
    list_filter = ['role', 'is_active', 'is_comment_blocked']
    ordering = ['-created_at']

    fieldsets = (
        ('Asosiy', {'fields': ('email', 'password', 'first_name', 'last_name', 'avatar')}),
        ('Rol va huquqlar', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser')}),
        ('Moderatsiya', {'fields': ('warning_count', 'is_comment_blocked')}),
        ('Vaqt', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    readonly_fields = ['created_at', 'updated_at']

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'role'),
        }),
    )

    actions = ['block_users', 'unblock_users', 'block_comments', 'unblock_comments']

    @admin.action(description='Bloklash')
    def block_users(self, request, queryset):
        queryset.update(is_active=False)

    @admin.action(description='Blokdan chiqarish')
    def unblock_users(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description='Izoh yozishni bloklash')
    def block_comments(self, request, queryset):
        queryset.update(is_comment_blocked=True)

    @admin.action(description='Izoh yozishni ochish')
    def unblock_comments(self, request, queryset):
        queryset.update(is_comment_blocked=False, warning_count=0)