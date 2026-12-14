"""
YESCRYPT — Security Tools katalogi modeli
==========================================
"""

import uuid
from django.db import models
from django.conf import settings


class ToolCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)
    icon = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class Tool(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200, verbose_name='Nomi')
    slug = models.SlugField(max_length=200, unique=True)
    short_description = models.CharField(max_length=300, verbose_name='Qisqa tavsif')
    description = models.TextField(verbose_name='To\'liq tavsif')
    category = models.ForeignKey(ToolCategory, on_delete=models.SET_NULL, null=True, related_name='tools')
    image = models.ImageField(upload_to='tools/', blank=True, null=True)
    install_command = models.TextField(blank=True, verbose_name='O\'rnatish buyrug\'i')
    usage_example = models.TextField(blank=True, verbose_name='Foydalanish namunasi')
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, verbose_name='Asosiy sahifada')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Tool'
        verbose_name_plural = 'Tools'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])

    def get_average_rating(self):
        agg = self.ratings.aggregate(avg=models.Avg('score'))
        val = agg.get('avg') or 0
        return round(val, 1)


class ToolLike(models.Model):
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tool_likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['tool', 'user']
        verbose_name = 'Tool Like'
        verbose_name_plural = 'Tool Likes'

    def __str__(self):
        return f'{self.user} → {self.tool}'


class ToolRating(models.Model):
    """Foydalanuvchi tool ga 1-5 yulduz berishi"""
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tool_ratings')
    score = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='Baho (1-5)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['tool', 'user']
        verbose_name = 'Tool Reyting'
        verbose_name_plural = 'Tool Reytinglar'

    def __str__(self):
        return f'{self.user} → {self.tool}: {self.score}★'