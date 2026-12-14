"""
YESCRYPT — Contact views (API endpoint'lar)
============================================
Bog'lanish formasi API.

Endpointlar:
  POST /api/v1/contact/   → Xabar yuborish (rate limit: 3/soat)

Xavfsizlik:
  - Rate limiting (IP asosida): 3 xabar/soat
  - reCAPTCHA v2 Invisible tekshiruvi (faqat production da)
  - Barcha maydonlar validatsiya qilinadi
  - IP manzil saqlanadi (spam uchun)
  - Email admin ga yuboriladi
"""

import logging

import requests
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.utils.html import escape
from django.core.mail import send_mail
from django.conf import settings

from .models import ContactMessage
from .serializers import ContactSerializer


logger = logging.getLogger(__name__)


def verify_recaptcha(token: str) -> bool:
    if settings.DEBUG:
        return True
    if not token or not settings.RECAPTCHA_SECRET_KEY:
        return False

    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data={'secret': settings.RECAPTCHA_SECRET_KEY, 'response': token},
            timeout=5,
        )
        response.raise_for_status()
        return response.json().get('success') is True
    except (requests.RequestException, ValueError):
        logger.warning('reCAPTCHA verification request failed')
        return False


class ContactCreateView(APIView):
    """
    Bog'lanish xabari yuborish.
    POST /api/v1/contact/

    Hamma yuborishi mumkin (login kerak emas).
    Rate limit: 3 xabar/soat (spam oldini olish uchun).

    Muvaffaqiyatli bo'lsa:
    - DB ga saqlanadi
    - Admin emailga HTML xabar ketadi
    """

    permission_classes = [permissions.AllowAny]

    @method_decorator(
        ratelimit(key='ip', rate='3/h', method='POST', block=True)
    )
    def post(self, request):
        # ── reCAPTCHA tekshiruvi ──────────────────────────────────────
        recaptcha_token = request.data.get('recaptcha_token', '')
        recaptcha_token = recaptcha_token.strip() if isinstance(recaptcha_token, str) else ''

        if not verify_recaptcha(recaptcha_token):
            return Response(
                {
                    'recaptcha': "reCAPTCHA tekshiruvi muvaffaqiyatsiz. Qayta urinib ko'ring."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ── Ma'lumotlarni validatsiya qilish ─────────────────────────
        serializer = ContactSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ── IP manzilni aniqlab saqlash ──────────────────────────────
        ip_address = self._get_client_ip(request)
        message = serializer.save(ip_address=ip_address)

        # ── Admin ga email yuborish ───────────────────────────────────
        # Xato bo'lsa ham sayt ishlayveradi (fail_silently=True)
        self._send_notification_email(message)

        return Response(
            {
                'message': 'Xabaringiz muvaffaqiyatli yuborildi!',
                'detail': 'Tez orada javob beramiz. Rahmat!',
            },
            status=status.HTTP_201_CREATED,
        )

    def _get_client_ip(self, request) -> str:
        return request.META.get(settings.CLIENT_IP_META_KEY) or request.META.get('REMOTE_ADDR', '0.0.0.0')

    def _send_notification_email(self, message) -> None:
        """
        Admin emailiga HTML bildirishnoma yuborish.
        Xato bo'lsa ham sayt ishini to'xtatmaydi.
        """
        try:
            subject = f'[Oultris] Yangi xabar: {message.subject}'

            plain_message = (
                f'Kimdan: {message.name}\n'
                f'Email: {message.email}\n'
                f'IP: {message.ip_address}\n'
                f'\n--- Xabar ---\n'
                f'{message.message}'
            )

            html_message = f"""
            <div style="font-family:monospace;background:#0d1117;color:#e5e5e5;padding:28px;border-radius:10px;max-width:600px;">
                <h2 style="color:#25a525;margin:0 0 20px 0;font-size:18px;">
                    📨 Yangi xabar — Oultris
                </h2>
                <table style="width:100%;border-collapse:collapse;">
                    <tr>
                        <td style="color:#6b7280;padding:10px 0;width:80px;vertical-align:top;">Ism:</td>
                        <td style="color:#e5e5e5;padding:10px 0;font-weight:bold;">{escape(message.name)}</td>
                    </tr>
                    <tr>
                        <td style="color:#6b7280;padding:10px 0;vertical-align:top;">Email:</td>
                        <td style="padding:10px 0;">
                            <a href="mailto:{escape(message.email)}" style="color:#25a525;text-decoration:none;">{escape(message.email)}</a>
                        </td>
                    </tr>
                    <tr>
                        <td style="color:#6b7280;padding:10px 0;vertical-align:top;">Mavzu:</td>
                        <td style="color:#e5e5e5;padding:10px 0;">{escape(message.subject)}</td>
                    </tr>
                    <tr>
                        <td style="color:#6b7280;padding:10px 0;vertical-align:top;">IP:</td>
                        <td style="color:#4b5563;padding:10px 0;font-size:12px;">{escape(message.ip_address)}</td>
                    </tr>
                </table>
                <div style="margin-top:16px;padding:16px;background:#161b22;border-left:3px solid #25a525;border-radius:4px;">
                    <p style="color:#6b7280;font-size:11px;margin:0 0 8px 0;text-transform:uppercase;letter-spacing:1px;">Xabar</p>
                    <p style="color:#e5e5e5;margin:0;white-space:pre-wrap;line-height:1.6;">{escape(message.message)}</p>
                </div>
                <p style="color:#374151;font-size:11px;margin-top:20px;padding-top:16px;border-top:1px solid #21262d;">
                    Oultris · Avtomatik bildirishnoma
                </p>
            </div>
            """

            recipient = getattr(settings, 'ADMIN_EMAIL', None) or settings.EMAIL_HOST_USER

            send_mail(
                subject=subject,
                message=plain_message,
                from_email=f'Oultris <{settings.EMAIL_HOST_USER}>',
                recipient_list=[recipient],
                html_message=html_message,
                fail_silently=True,
            )

        except Exception:
            # Email xatosi API javobiga ta'sir qilmasin
            pass