"""
YESCRYPT — Email tasdiqlash modeli
====================================
Ro'yxatdan o'tgandan keyin email tasdiqlash uchun.
"""

import uuid
from datetime import timedelta
from django.db import models
from django.utils import timezone
from django.conf import settings


class EmailVerificationToken(models.Model):
    """
    Email tasdiqlash tokeni.
    Har bir ro'yxatdan o'tishda yaratiladi.
    24 soat amal qiladi.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='email_verification'
    )
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Email tasdiqlash tokeni'
        verbose_name_plural = 'Email tasdiqlash tokenlari'

    def __str__(self):
        return f"{self.user.email} — {'tasdiqlangan' if self.is_verified else 'tasdiqlanmagan'}"

    @property
    def is_expired(self):
        """Token 24 soatdan o'tgan bo'lsa eskirgan"""
        return timezone.now() > self.created_at + timedelta(hours=24)

    @classmethod
    def generate_token(cls, user):
        """Yangi token yaratish yoki mavjudini yangilash"""
        import secrets
        token = secrets.token_urlsafe(48)
        obj, _ = cls.objects.update_or_create(
            user=user,
            defaults={'token': token, 'is_verified': False}
        )
        return obj


class LoginAttempt(models.Model):
    """
    Login urinishlarini kuzatish.
    Brute force himoyasi uchun.
    """
    ip_address = models.GenericIPAddressField()
    email = models.EmailField(blank=True)
    success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Login urinishi'
        verbose_name_plural = 'Login urinishlari'
        indexes = [
            models.Index(fields=['ip_address', 'created_at']),
            models.Index(fields=['email', 'created_at']),
        ]

    @classmethod
    def get_recent_failures(cls, ip_address, email='', minutes=30):
        """Oxirgi N daqiqadagi muvaffaqiyatsiz urinishlar soni"""
        since = timezone.now() - timedelta(minutes=minutes)
        qs = cls.objects.filter(
            ip_address=ip_address,
            success=False,
            created_at__gte=since
        )
        if email:
            qs = qs | cls.objects.filter(
                email=email,
                success=False,
                created_at__gte=since
            )
        return qs.distinct().count()

    @classmethod
    def is_blocked(cls, ip_address, email=''):
        """
        IP yoki email bloklanganmi?
        30 daqiqada 10 ta muvaffaqiyatsiz urinish = bloklash
        """
        return cls.get_recent_failures(ip_address, email) >= 10