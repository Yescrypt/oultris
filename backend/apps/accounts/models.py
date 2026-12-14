"""
YESCRYPT — Foydalanuvchilar modeli
====================================
Standart Django User modeli kengaytirilgan.
UUID primary key ishlatiladi (xavfsizroq).
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager


class UserManager(BaseUserManager):
    """
    Foydalanuvchi yaratish uchun maxsus manager.
    Email orqali ro'yxatdan o'tiladi (username emas).
    """

    def create_user(self, email, password=None, **extra_fields):
        """Oddiy foydalanuvchi yaratish"""
        if not email:
            raise ValueError('Email majburiy!')
        email = self.normalize_email(email)  # email@GMAIL.COM → email@gmail.com
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # Argon2 bilan hash qiladi
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Admin (superuser) yaratish"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Asosiy foydalanuvchi modeli.

    Rollar:
    - admin: To'liq huquq
    - user: Oddiy foydalanuvchi
    """

    # ========================
    # PRIMARY KEY — UUID
    # ========================
    # UUID ishlatish sababi: /api/users/1/ o'rniga /api/users/abc-123-def/
    # Bu orqali foydalanuvchilar sonini aniqlash mumkin emas
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name='ID'
    )

    # ========================
    # ASOSIY MA'LUMOTLAR
    # ========================
    first_name = models.CharField(max_length=50, verbose_name='Ism')
    last_name = models.CharField(max_length=50, verbose_name='Familiya')
    email = models.EmailField(unique=True, verbose_name='Email')
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Profil rasmi'
    )

    # ========================
    # ROL TIZIMI
    # ========================
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('user', 'Foydalanuvchi'),
    ]
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user',
        verbose_name='Rol'
    )

    # ========================
    # HOLAT
    # ========================
    is_active = models.BooleanField(default=True, verbose_name='Faol')
    is_staff = models.BooleanField(default=False, verbose_name='Staff')

    # ========================
    # OGOHLANTIRISH TIZIMI
    # ========================
    # 3 ta ogohlantirish = comment yoza olmaydi
    warning_count = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Ogohlantirishlar soni'
    )
    is_comment_blocked = models.BooleanField(
        default=False,
        verbose_name='Izoh yozish bloklangan'
    )

    # ========================
    # VAQT BELGILARI
    # ========================
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ro\'yxatdan o\'tgan sana')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Yangilangan sana')

    # Email orqali login
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = UserManager()

    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    @property
    def full_name(self):
        """To'liq ism"""
        return f"{self.first_name} {self.last_name}"

    @property
    def is_admin(self):
        """Admin ekanligini tekshirish"""
        return self.role == 'admin'

    def add_warning(self):
        """Ogohlantirish qo'shish. 3 taga yetsa bloklaydi."""
        self.warning_count += 1
        if self.warning_count >= 3:
            self.is_comment_blocked = True
        self.save()

    def unblock_comments(self):
        """Admin tomonidan blokdan chiqarish"""
        self.is_comment_blocked = False
        self.save()


# Import auth-related models so Django registers them during app loading.
from .models_security import EmailVerificationToken, LoginAttempt  # noqa: E402,F401
