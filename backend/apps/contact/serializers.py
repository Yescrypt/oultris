"""
YESCRYPT — Contact serializers
================================
Bog'lanish formasi uchun serializer.
Barcha maydonlar validatsiya bilan.
"""

from rest_framework import serializers
from .models import ContactMessage


class ContactSerializer(serializers.ModelSerializer):
    """
    Bog'lanish formasi serializer.

    Foydalanuvchi yuboradi:
    - name: Ism (2-100 belgi)
    - email: Email manzil
    - subject: Mavzu (5-200 belgi)
    - message: Xabar matni (10-2000 belgi)
    """

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']

    def validate_name(self, value):
        """Ism kamida 2 ta belgi"""
        if len(value.strip()) < 2:
            raise serializers.ValidationError('Ism kamida 2 ta belgi bo\'lishi kerak!')
        return value.strip()

    def validate_subject(self, value):
        """Mavzu kamida 5 ta belgi"""
        if len(value.strip()) < 5:
            raise serializers.ValidationError('Mavzu kamida 5 ta belgi bo\'lishi kerak!')
        return value.strip()

    def validate_message(self, value):
        """Xabar kamida 10 ta belgi"""
        if len(value.strip()) < 10:
            raise serializers.ValidationError('Xabar kamida 10 ta belgi bo\'lishi kerak!')
        if len(value.strip()) > 2000:
            raise serializers.ValidationError('Xabar 2000 ta belgidan oshmasin!')
        return value.strip()