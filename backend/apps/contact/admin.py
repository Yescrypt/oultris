from django.contrib import admin
from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'ip_address', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    list_editable = ['is_read']
    readonly_fields = ['ip_address', 'created_at']

    fieldsets = (
        ('Kimdan', {'fields': ('name', 'email', 'ip_address')}),
        ('Xabar', {'fields': ('subject', 'message')}),
        ('Holat', {'fields': ('is_read', 'created_at')}),
    )