"""
YESCRYPT — Blog modeli
=======================
Rich text, like, reyting, ko'rishlar bilan.
"""

import uuid
from django.db import models
from django.conf import settings
from django_ckeditor_5.fields import CKEditor5Field


class BlogCategory(models.Model):
    """Blog kategoriyalari"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)

    class Meta:
        verbose_name = 'Blog kategoriya'
        verbose_name_plural = 'Blog kategoriyalar'

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    """
    Blog posti modeli.
    CKEditor bilan rich text (bold, rang, link, kod blok).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    title = models.CharField(max_length=200, verbose_name='Sarlavha')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    short_description = models.CharField(max_length=300, verbose_name='Qisqa tavsif')

    # Rich text — CKEditor
    content = CKEditor5Field(config_name='extends', verbose_name='Mazmun')

    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='posts',
        verbose_name='Kategoriya'
    )
    image = models.ImageField(upload_to='blog/', verbose_name='Muqova rasmi')

    # Statistika
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)

    # SEO
    meta_title = models.CharField(max_length=60, blank=True, verbose_name='Meta title')
    meta_description = models.CharField(max_length=160, blank=True, verbose_name='Meta description')

    is_active = models.BooleanField(default=True, verbose_name='Faol')
    is_featured = models.BooleanField(default=False, verbose_name='Asosiy sahifada')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Blog post'
        verbose_name_plural = 'Blog postlar'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return self.title

    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])


class BlogLike(models.Model):
    """Blog postiga like"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['post', 'user']


class BlogRating(models.Model):
    """Blog posti reytingi"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['post', 'user']