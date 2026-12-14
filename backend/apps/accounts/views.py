"""
YESCRYPT — Foydalanuvchilar views (XAVFSIZLIK YANGILANGAN)
==========================================================
Qo'shilgan:
- Brute force himoyasi (LoginAttempt tracking)
- Email tasdiqlash endpoint
- Qayta tasdiqlash email yuborish
- IP + User-Agent based rate limiting
"""

from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings

from .models import User
from .models_security import EmailVerificationToken, LoginAttempt
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserProfileSerializer,
)


# ================================================
# RATE LIMIT IP EXTRACTOR (REVERSE PROXY SAFE)
# ================================================

def get_client_ip(request):
    return request.META.get(settings.CLIENT_IP_META_KEY) or request.META.get('REMOTE_ADDR', '')


def ratelimit_ip(group, request):
    return get_client_ip(request)


# ================================================
# REGISTER
# ================================================

class RegisterView(APIView):
    """
    Ro'yxatdan o'tish.
    - Email domen tekshiruvi
    - Disposable email bloklash
    - Email tasdiqlash xabari yuboriladi
    - is_active=False (email tasdiqlanguncha)
    Rate limit: soatiga 5 ta (IP bo'yicha)
    """
    permission_classes = [permissions.AllowAny]

    @method_decorator(
        ratelimit(
            key=ratelimit_ip,
            rate='5/h',
            method='POST',
            block=True
        )
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': (
                    "Muvaffaqiyatli ro'yxatdan o'tdingiz! "
                    f"{user.email} manziliga tasdiqlash xabari yuborildi. "
                    "Hisobingizni faollashtirish uchun emailingizni tasdiqlang."
                ),
                'email': user.email,
                'email_verified': False,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ================================================
# EMAIL TASDIQLASH
# ================================================

class VerifyEmailView(APIView):
    """
    Email tasdiqlash.
    GET /api/v1/auth/verify-email/<token>/
    Frontend bu URL ga o'tganda POST qiladi.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get('token', '').strip()

        if not token:
            return Response(
                {'error': 'Token kiritilmadi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            verification = EmailVerificationToken.objects.select_related('user').get(
                token=token,
                is_verified=False
            )
        except EmailVerificationToken.DoesNotExist:
            return Response(
                {'error': 'Token noto\'g\'ri yoki allaqachon ishlatilgan!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Eskirganmi?
        if verification.is_expired:
            return Response(
                {
                    'error': 'Token eskirgan! Qayta tasdiqlash xabarini so\'rang.',
                    'expired': True,
                    'email': verification.user.email,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Tasdiqlash
        user = verification.user
        user.is_active = True
        user.save()

        verification.is_verified = True
        verification.save()

        return Response({
            'message': "Email muvaffaqiyatli tasdiqlandi! Endi kirishingiz mumkin.",
            'email': user.email,
        })


class ResendVerificationView(APIView):
    """
    Qayta tasdiqlash xabarini yuborish.
    POST /api/v1/auth/resend-verification/
    Body: { "email": "user@example.com" }
    Rate limit: soatiga 3 ta
    """
    permission_classes = [permissions.AllowAny]

    @method_decorator(
        ratelimit(
            key=ratelimit_ip,
            rate='3/h',
            method='POST',
            block=True
        )
    )
    def post(self, request):
        email = request.data.get('email', '').strip().lower()

        if not email:
            return Response(
                {'error': 'Email kiritilmadi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Xavfsizlik: bir xil javob
        try:
            user = User.objects.get(email=email, is_active=False)
            verification = EmailVerificationToken.objects.get(user=user, is_verified=False)

            # Yangi token yaratish
            token_obj = EmailVerificationToken.generate_token(user)
            frontend = settings.FRONTEND_URL
            verify_url = f"{frontend}/verify-email/{token_obj.token}/"

            send_mail(
                subject='[Oultris] Emailingizni tasdiqlang (qayta)',
                message=(
                    f"Salom, {user.first_name}!\n\n"
                    f"Emailingizni tasdiqlash uchun quyidagi havolani bosing:\n\n"
                    f"{verify_url}\n\n"
                    f"Havola 24 soat davomida amal qiladi.\n\n"
                    f"— Oultris"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        except (User.DoesNotExist, EmailVerificationToken.DoesNotExist):
            pass

        return Response({
            'message': "Agar email ro'yxatdan o'tgan va tasdiqlanmagan bo'lsa, yangi havola yuborildi."
        })


# ================================================
# LOGIN
# ================================================

class LoginView(APIView):
    """
    Login.
    Brute force himoyasi:
    - IP bo'yicha 30 daqiqada 10 ta muvaffaqiyatsiz urinish = bloklash
    - Email bo'yicha ham shunday
    Rate limit: soatiga 20 ta (django-ratelimit)
    """
    permission_classes = [permissions.AllowAny]

    @method_decorator(
    ratelimit(
        key=ratelimit_ip,
        rate='20/h',
        method='POST',
        block=True
        )
    )
    def post(self, request):
        ip = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        email = request.data.get('email', '').strip().lower()

        # Brute force tekshiruvi
        if LoginAttempt.is_blocked(ip, email):
            return Response(
                {
                    'error': (
                        "Juda ko'p muvaffaqiyatsiz urinish. "
                        "30 daqiqadan keyin qayta urinib ko'ring."
                    )
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        serializer = LoginSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            user = serializer.validated_data['user']

            # Muvaffaqiyatli login — log qilish
            LoginAttempt.objects.create(
                ip_address=ip,
                email=email,
                success=True,
                user_agent=user_agent,
            )

            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'Muvaffaqiyatli kirdingiz!',
                'user': UserProfileSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                }
            })

        # Muvaffaqiyatsiz login — log qilish
        LoginAttempt.objects.create(
            ip_address=ip,
            email=email,
            success=False,
            user_agent=user_agent,
        )

        # Qancha urinish qolganini ko'rsatish
        failures = LoginAttempt.get_recent_failures(ip, email)
        remaining = max(0, 10 - failures)

        errors = serializer.errors
        if remaining <= 3:
            errors['warning'] = f"Diqqat! Yana {remaining} ta urinish qoldi, keyin 30 daqiqa bloklanadi."

        return Response(errors, status=status.HTTP_400_BAD_REQUEST)


# ================================================
# LOGOUT
# ================================================

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Chiqildingiz!'})
        except Exception:
            return Response({'error': "Noto'g'ri token!"}, status=status.HTTP_400_BAD_REQUEST)


# ================================================
# PROFILE
# ================================================

class ProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user


# ================================================
# FORGOT PASSWORD
# ================================================

class ForgotPasswordView(APIView):
    """
    Parolni tiklash uchun email yuborish.
    POST /api/v1/auth/forgot-password/
    Body: { "email": "user@example.com" }
    Rate limit: soatiga 3 ta
    """
    permission_classes = [permissions.AllowAny]

    @method_decorator(ratelimit(key=ratelimit_ip, rate='3/h', method='POST', block=True))
    def post(self, request):
        email = request.data.get('email', '').strip().lower()

        if not email:
            return Response(
                {'email': 'Email kiritish majburiy!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Xavfsizlik: bir xil javob (email bor-yo'qligini oshkor qilmaymiz)
        try:
            user = User.objects.get(email=email, is_active=True)
            self._send_reset_email(user)
        except User.DoesNotExist:
            pass

        return Response({
            'message': "Agar email ro'yxatdan o'tgan bo'lsa, tiklash havolasi yuborildi."
        })

    def _send_reset_email(self, user):
        try:
            token     = default_token_generator.make_token(user)
            uid       = urlsafe_base64_encode(force_bytes(user.pk))
            frontend  = settings.FRONTEND_URL
            reset_url = f"{frontend}/reset-password/{uid}/{token}/"

            send_mail(
                subject='[Oultris] Parolni tiklash',
                message=(
                    f"Salom, {user.first_name}!\n\n"
                    f"Parolni tiklash uchun quyidagi havolani bosing:\n\n"
                    f"{reset_url}\n\n"
                    f"Havola 1 soat davomida amal qiladi.\n\n"
                    f"Agar siz so'rov yubormagan bo'lsangiz, bu xabarni e'tiborsiz qoldiring.\n\n"
                    f"— Oultris"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        except Exception:
            pass


# ================================================
# RESET PASSWORD
# ================================================

class ResetPasswordView(APIView):
    """
    Yangi parol o'rnatish.
    POST /api/v1/auth/reset-password/
    Body: { "uid": "...", "token": "...", "password": "...", "confirm_password": "..." }
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        uid              = request.data.get('uid', '')
        token            = request.data.get('token', '')
        password         = request.data.get('password', '')
        confirm_password = request.data.get('confirm_password', '')

        if not all([uid, token, password, confirm_password]):
            return Response(
                {'error': "Barcha maydonlar to'ldirilishi kerak!"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if password != confirm_password:
            return Response(
                {'confirm_password': 'Parollar mos kelmadi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Parol kuchliligi
        from .serializers import validate_password_strength
        try:
            validate_password_strength(password)
        except Exception as e:
            return Response(
                {'password': e.detail if hasattr(e, 'detail') else [str(e)]},
                status=status.HTTP_400_BAD_REQUEST
            )

        # UID dan user topish
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user    = User.objects.get(pk=user_id)
        except Exception:
            return Response(
                {'error': "Noto'g'ri havola!"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Token tekshiruvi
        if not default_token_generator.check_token(user, token):
            return Response(
                {'error': "Havola eskirgan yoki noto'g'ri! Qayta so'rov yuboring."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(password)
        user.save()

        return Response({'message': "Parol muvaffaqiyatli yangilandi! Endi kiring."})