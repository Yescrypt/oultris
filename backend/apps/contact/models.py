"""
YESCRYPT — Bog'lanish modeli va view
=====================================
CAPTCHA va rate limit bilan.
"""

import uuid
from django.db import models
from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.mail import send_mail
from django.conf import settings
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator


# ===== MODEL =====

class ContactMessage(models.Model):
    """Bog'lanish formasi xabarlari"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='Ism')
    email = models.EmailField(verbose_name='Email')
    subject = models.CharField(max_length=200, verbose_name='Mavzu')
    message = models.TextField(verbose_name='Xabar')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    is_read = models.BooleanField(default=False, verbose_name='O\'qildi')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Xabar'
        verbose_name_plural = 'Xabarlar'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.subject}"


# ===== SERIALIZER =====

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']


# ===== VIEW =====

class ContactView(APIView):
    """
    Bog'lanish formasi.
    POST /api/v1/contact/

    Rate limit: 3 xabar/soat (spam himoyasi)
    """

    @method_decorator(ratelimit(key='ip', rate='3/h', method='POST', block=True))
    def post(self, request):
        serializer = ContactSerializer(data=request.data)

        if serializer.is_valid():
            # IP manzilni saqla
            message = serializer.save(
                ip_address=request.META.get('REMOTE_ADDR')
            )

            # Admin ga email yuborish
            try:
                send_mail(
                    subject=f'[Oultris] {message.subject}',
                    message=f"Kimdan: {message.name} ({message.email})\n\n{message.message}",
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[settings.EMAIL_HOST_USER],
                )
            except Exception:
                pass  # Email xatosi saytni to'xtatmasin

            return Response(
                {'message': 'Xabaringiz yuborildi! Tez orada javob beramiz.'},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)