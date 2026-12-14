"""
YESCRYPT — Core modellari
==========================
Saytning umumiy sozlamalari shu yerda saqlanadi.

Modellar:
  1. SiteSettings  — sayt nomi, logo, about matni, CTA tugma
  2. SocialLink    — social media havolalar (inspect da ko'rinmasin)
  3. FAQ           — Ko'p so'raladigan savollar
  4. SiteStats     — Umumiy statistika (foydalanuvchilar, views, ...)
"""

import uuid
from django.db import models


class SiteSettings(models.Model):
    """
    Sayt umumiy sozlamalari.
    Faqat BITTA yozuv bo'ladi (Singleton pattern).
    Admin paneldan o'zgartiriladi.

    Nima saqlanadi:
    - Sayt nomi, tavsif
    - Hero section matni
    - CTA tugma matni va linki
    - SEO meta taglar
    - Footer matni
    """

    # Singleton uchun — id har doim 1
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)

    # ========================
    # SAYT ASOSIY MA'LUMOTLAR
    # ========================
    site_name = models.CharField(
        max_length=100,
        default='Oultris',
        verbose_name='Sayt nomi'
    )
    site_tagline = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Qisqa tavsif (tagline)',
        help_text='Masalan: Kiberxavfsizlik mutaxassisi'
    )

    # ========================
    # HERO SECTION
    # ========================
    hero_title = models.CharField(
        max_length=200,
        default='Kiberxavfsizlik mutaxassisi',
        verbose_name='Hero sarlavha'
    )
    hero_subtitle = models.TextField(
        blank=True,
        verbose_name='Hero qisqa matn',
        help_text='Hero section da chap tomonda ko\'rinadigan matn'
    )

    # ========================
    # CTA (Call to Action) TUGMA
    # ========================
    cta_text = models.CharField(
        max_length=50,
        default='Bog\'lanish',
        verbose_name='CTA tugma matni'
    )
    cta_url = models.CharField(
        max_length=200,
        default='/contact',
        verbose_name='CTA tugma linki'
    )

    # ========================
    # SEO
    # ========================
    meta_title = models.CharField(
        max_length=60,
        blank=True,
        verbose_name='Meta title',
        help_text='Brauzer tabida ko\'rinadigan sarlavha (max 60 belgi)'
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        verbose_name='Meta description',
        help_text='Google qidiruv natijasida ko\'rinadigan tavsif (max 160 belgi)'
    )

    # ========================
    # FOOTER
    # ========================
    footer_text = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Footer qisqa matn'
    )
    copyright_text = models.CharField(
        max_length=100,
        default='© Oultris. Barcha huquqlar himoyalangan.',
        verbose_name='Copyright matni'
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Sayt sozlamalari'
        verbose_name_plural = 'Sayt sozlamalari'

    def __str__(self):
        return f'Sayt sozlamalari — {self.site_name}'

    def save(self, *args, **kwargs):
        """Faqat bitta yozuv bo'lishini ta'minlash (Singleton)"""
        self.id = 1
        super().save(*args, **kwargs)

    @classmethod
    def get(cls):
        """Sozlamalarni olish. Yo'q bo'lsa — default yaratadi."""
        obj, created = cls.objects.get_or_create(id=1)
        return obj


class SocialLink(models.Model):
    """
    Social media havolalar.

    MUHIM XAVFSIZLIK:
    URL lar faqat backendda saqlanadi.
    Frontend faqat platform nomini ko'radi.
    Inspect qilganda href ko'rinmaydi — JavaScript orqali ochiladi.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    PLATFORM_CHOICES = [
        ('github',    'GitHub'),
        ('telegram',  'Telegram'),
        ('linkedin',  'LinkedIn'),
        ('twitter',   'Twitter / X'),
        ('youtube',   'YouTube'),
        ('instagram', 'Instagram'),
        ('email',     'Email'),
        ('other',     'Boshqa'),
    ]

    platform = models.CharField(
        max_length=20,
        choices=PLATFORM_CHOICES,
        verbose_name='Platform'
    )
    # URL inspect da ko'rinmaydi — frontend /api/core/socials/ dan oladi
    # va JavaScript onclick bilan ochadi
    url = models.URLField(verbose_name='Havola URL')

    icon_class = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Icon klassi',
        help_text='CSS icon klassi (masalan: fab fa-github)'
    )

    is_active = models.BooleanField(default=True, verbose_name='Faol')
    order = models.PositiveSmallIntegerField(default=0, verbose_name='Tartib')

    class Meta:
        verbose_name = 'Social havola'
        verbose_name_plural = 'Social havolalar'
        ordering = ['order']

    def __str__(self):
        return f'{self.get_platform_display()}'


class FAQ(models.Model):
    """
    Ko'p so'raladigan savollar.
    Home sahifada accordion ko'rinishida.
    Admin paneldan boshqariladi.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    question = models.CharField(max_length=300, verbose_name='Savol')
    answer = models.TextField(verbose_name='Javob')

    is_active = models.BooleanField(default=True, verbose_name='Faol')
    order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Tartib',
        help_text='Kichik raqam — yuqorida ko\'rinadi'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQ'
        ordering = ['order', 'created_at']

    def __str__(self):
        return self.question[:80]


class SiteStats(models.Model):
    """
    Sayt umumiy statistikasi.
    Singleton — faqat bitta yozuv.

    Kundalik cron job yoki signal bilan yangilanadi.
    Frontend home sahifada raqamlar ko'rsatish uchun.

    Masalan:
      "50+ loyiha"
      "100+ tools"
      "1000+ foydalanuvchi"
    """

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)

    total_projects = models.PositiveIntegerField(default=0, verbose_name='Loyihalar soni')
    total_tools = models.PositiveIntegerField(default=0, verbose_name='Tools soni')
    total_blog_posts = models.PositiveIntegerField(default=0, verbose_name='Blog postlar soni')
    total_users = models.PositiveIntegerField(default=0, verbose_name='Foydalanuvchilar soni')
    total_views = models.PositiveIntegerField(default=0, verbose_name='Umumiy ko\'rishlar')

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Sayt statistikasi'
        verbose_name_plural = 'Sayt statistikasi'

    def __str__(self):
        return f'Statistika (yangilangan: {self.updated_at:%d.%m.%Y})'

    def save(self, *args, **kwargs):
        self.id = 1
        super().save(*args, **kwargs)

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(id=1)
        return obj

    def refresh(self):
        """
        Barcha statistikani hisoblaydi va yangilaydi.
        Admin panelda tugma orqali yoki cron job da ishlatiladi.
        """
        from apps.projects.models import Project
        from apps.tools.models import Tool
        from apps.blog.models import BlogPost
        from apps.accounts.models import User

        self.total_projects = Project.objects.filter(is_active=True).count()
        self.total_tools = Tool.objects.filter(is_active=True).count()
        self.total_blog_posts = BlogPost.objects.filter(is_active=True).count()
        self.total_users = User.objects.filter(is_active=True).count()

        # Barcha views yig'indisi
        from django.db.models import Sum
        p_views = Project.objects.aggregate(s=Sum('views_count'))['s'] or 0
        t_views = Tool.objects.aggregate(s=Sum('views_count'))['s'] or 0
        b_views = BlogPost.objects.aggregate(s=Sum('views_count'))['s'] or 0
        self.total_views = p_views + t_views + b_views

        self.save()