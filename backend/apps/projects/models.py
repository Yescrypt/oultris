"""
YESCRYPT — Loyihalar modeli
============================
Portfolio loyihalarini boshqarish.
"""

import uuid
from django.db import models
from django.conf import settings
from django_ckeditor_5.fields import CKEditor5Field


class Category(models.Model):
    """Loyiha kategoriyalari (Web Security, Network, Malware, ...)"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, verbose_name='Nom')
    slug = models.SlugField(max_length=50, unique=True, verbose_name='Slug')

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'

    def __str__(self):
        return self.name


class Project(models.Model):
    """
    Loyiha modeli.

    Admin panel orqali qo'shiladi.
    UUID primary key — URL da ID ko'rinmaydi.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # ========================
    # ASOSIY MA'LUMOTLAR
    # ========================
    title = models.CharField(max_length=200, verbose_name='Sarlavha')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    short_description = models.CharField(max_length=300, verbose_name='Qisqa tavsif')
    description = CKEditor5Field(config_name='extends', verbose_name="To'liq tavsif")

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='projects',
        verbose_name='Kategoriya'
    )

    image = models.ImageField(
        upload_to='projects/',
        verbose_name='Rasm'
    )

    # ========================
    # O'RNATISH VA ISHLATISH
    # ========================
    install_command = models.TextField(
        blank=True,
        null=True,
        verbose_name="O'rnatish buyrug'i",
        help_text="Masalan: git clone https://... yoki pip install ..."
    )
    usage = CKEditor5Field(
        config_name='extends',
        blank=True,
        null=True,
        verbose_name="Ishlatish ko'rsatmasi",
        help_text="Loyihani qanday ishlatish haqida batafsil ko'rsatma"
    )

    # ========================
    # TASHQI HAVOLALAR
    # ========================
    github_url = models.URLField(blank=True, null=True, verbose_name='GitHub URL')
    demo_url = models.URLField(blank=True, null=True, verbose_name='Demo URL')

    # ========================
    # STATISTIKA
    # ========================
    views_count = models.PositiveIntegerField(default=0, verbose_name="Ko'rishlar soni")
    likes_count = models.PositiveIntegerField(default=0, verbose_name="Like'lar soni")

    # ========================
    # ADMIN BOSHQARUVI
    # ========================
    is_featured = models.BooleanField(default=False, verbose_name='Asosiy sahifada')
    is_active = models.BooleanField(default=True, verbose_name='Faol')

    # ========================
    # VAQT
    # ========================
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Loyiha'
        verbose_name_plural = 'Loyihalar'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_featured']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.title

    def increment_views(self):
        """Detail sahifa ochilganda views ni oshirish"""
        self.views_count += 1
        self.save(update_fields=['views_count'])


class ProjectLike(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['project', 'user']
        verbose_name = 'Like'


class ProjectRating(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_ratings'
    )
    score = models.PositiveSmallIntegerField(
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        verbose_name='Baho'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['project', 'user']
        verbose_name = 'Reyting'