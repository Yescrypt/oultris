"""
YESCRYPT — Foydalanuvchilar serializer (YANGILANGAN)
=====================================================
Qo'shilgan:
- Email domen tekshiruvi (disposable bloklash)
- Email tasdiqlash majburiyligi
"""

import re
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
from .models import User
from .utils.email_validator import validate_email_domain


def validate_password_strength(password):
    """
    Parol kuchliligini tekshiradi.
    Talablar:
    - Kamida 8 ta belgi
    - Kamida 1 ta katta harf (A-Z)
    - Kamida 1 ta kichik harf (a-z)
    - Kamida 1 ta raqam (0-9)
    - Kamida 1 ta maxsus belgi (!@#$%...)
    """
    errors = []

    if len(password) < 8:
        errors.append("Kamida 8 ta belgi bo'lishi kerak.")
    if not re.search(r'[A-Z]', password):
        errors.append("Kamida 1 ta katta harf (A-Z) bo'lishi kerak.")
    if not re.search(r'[a-z]', password):
        errors.append("Kamida 1 ta kichik harf (a-z) bo'lishi kerak.")
    if not re.search(r'\d', password):
        errors.append("Kamida 1 ta raqam (0-9) bo'lishi kerak.")
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Kamida 1 ta maxsus belgi (!@#$...) bo'lishi kerak.")

    if errors:
        raise serializers.ValidationError(errors)

    return password


class RegisterSerializer(serializers.ModelSerializer):
    """
    Ro'yxatdan o'tish serializer.
    confirm_password maydoni DB ga saqlanmaydi, faqat tekshirish uchun.
    """
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password', 'confirm_password']
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def validate_email(self, value):
        """
        Email tekshiruvi:
        1. Domen whitelist / MX record
        2. Disposable email bloklash
        3. Shubhali pattern bloklash
        """
        email = value.strip().lower()

        # Email domain va disposable tekshiruvi
        try:
            validate_email_domain(email)
        except Exception as e:
            raise serializers.ValidationError(str(e))

        # Allaqachon ro'yxatdan o'tganmi?
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan!")

        return email

    def validate_password(self, value):
        """Parol kuchliligini tekshirish"""
        return validate_password_strength(value)

    def validate(self, data):
        """Parollar mos kelishini tekshirish"""
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({'confirm_password': 'Parollar mos kelmadi!'})
        return data

    def create(self, validated_data):
        """
        Foydalanuvchi yaratish.
        is_active=False — email tasdiqlanguncha faol emas.
        """
        validated_data.pop('confirm_password')
        user = User.objects.create_user(
            **validated_data,
            is_active=False,  # Email tasdiqlanguncha faol emas!
        )
        # Email tasdiqlash tokenini yaratib yuborish
        self._send_verification_email(user)
        return user

    def _send_verification_email(self, user):
        """Email tasdiqlash xabarini yuborish"""
        from .models_security import EmailVerificationToken
        try:
            token_obj = EmailVerificationToken.generate_token(user)
            frontend = settings.FRONTEND_URL
            verify_url = f"{frontend}/verify-email/{token_obj.token}/"

            send_mail(
                subject='[Oultris] Emailingizni tasdiqlang',
                message=(
                    f"Salom, {user.first_name}!\n\n"
                    f"Ro'yxatdan o'tganingiz uchun rahmat!\n\n"
                    f"Hisobingizni faollashtirish uchun quyidagi havolani bosing:\n\n"
                    f"{verify_url}\n\n"
                    f"Havola 24 soat davomida amal qiladi.\n\n"
                    f"Agar siz ro'yxatdan o'tmagan bo'lsangiz, bu xabarni e'tiborsiz qoldiring.\n\n"
                    f"— Oultris"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:
            # Email yuborilmasa ham user yaratilgan — admin log qilsin
            pass


class LoginSerializer(serializers.Serializer):
    """
    Login serializer.
    Brute force tekshiruvi views da amalga oshiriladi.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data['email'].strip().lower()
        password = data['password']

        user = authenticate(
            request=self.context.get('request'),
            username=email,
            password=password
        )

        if not user:
            raise serializers.ValidationError("Email yoki parol noto'g'ri!")

        if not user.is_active:
            # Email tasdiqlanmagan vs bloklangan farqi
            from .models_security import EmailVerificationToken
            try:
                verification = EmailVerificationToken.objects.get(user=user)
                if not verification.is_verified:
                    raise serializers.ValidationError(
                        "Emailingiz tasdiqlanmagan! "
                        "Pochta qutingizni tekshiring yoki qayta tasdiqlash xabarini so'rang."
                    )
            except EmailVerificationToken.DoesNotExist:
                pass
            raise serializers.ValidationError("Hisobingiz bloklangan!")

        data['user'] = user
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    """Foydalanuvchi profil ma'lumotlari"""
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'first_name', 'last_name', 'full_name',
            'email', 'avatar', 'role',
            'warning_count', 'is_comment_blocked',
            'created_at'
        ]
        read_only_fields = [
            'id', 'email', 'role',
            'warning_count', 'is_comment_blocked',
            'created_at'
        ]


class UserPublicSerializer(serializers.ModelSerializer):
    """Ommaviy profil"""
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = ['id', 'full_name', 'avatar', 'created_at']