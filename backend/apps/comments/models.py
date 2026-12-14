"""
YESCRYPT — Izohlar modeli
==========================
Blog, Project va Tools uchun universal izoh tizimi.
Telegram uslubida — reply imkoniyati bilan.
"""

import uuid
from django.db import models
from django.conf import settings


class Comment(models.Model):
    """
    Universal izoh modeli.

    content_type orqali qaysi modelga tegishli ekanligini belgilaydi:
    - 'project'
    - 'blog'
    - 'tool'
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # ========================
    # QAYSI MODELGA TEGISHLI
    # ========================
    CONTENT_TYPES = [
        ('project', 'Loyiha'),
        ('blog', 'Blog'),
        ('tool', 'Tool'),
    ]
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPES)
    # Tegishli element UUID si (project.id, blog.id yoki tool.id)
    object_id = models.UUIDField()

    # ========================
    # IZOH MA'LUMOTLARI
    # ========================
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Foydalanuvchi'
    )
    text = models.TextField(max_length=1000, verbose_name='Matn')

    # ========================
    # REPLY (JAVOB) TIZIMI
    # ========================
    # Agar None bo'lsa — asosiy izoh
    # Agar to'ldirilgan bo'lsa — javob
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Asosiy izoh'
    )

    # ========================
    # MODERATSIYA
    # ========================
    is_active = models.BooleanField(default=True, verbose_name='Faol')
    # Admin tomonidan o'chirilganda sabab saqlanadi
    deleted_reason = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='O\'chirish sababi'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Izoh'
        verbose_name_plural = 'Izohlar'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.user.full_name}: {self.text[:50]}..."


class CommentWarning(models.Model):
    """
    Foydalanuvchiga berilgan ogohlantirish.
    Qaysi izoh, qaysi so'z sabab bo'lganini saqlaydi.
    Foydalanuvchi profilida ko'rinadi.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='warnings',
        verbose_name='Foydalanuvchi'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.SET_NULL,
        null=True,
        related_name='warnings',
        verbose_name='Izoh'
    )
    reason = models.CharField(max_length=200, verbose_name='Sabab')
    given_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='given_warnings',
        verbose_name='Kim berdi'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ogohlantirish'
        verbose_name_plural = 'Ogohlantirishlar'
        ordering = ['-created_at']