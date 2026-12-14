"""
YESCRYPT — Comments serializers
=================================
Izohlar uchun serializer.
Reply (javob) tizimi bilan — Telegram uslubi.
"""

from rest_framework import serializers
from .models import Comment, CommentWarning


class ReplySerializer(serializers.ModelSerializer):
    """
    Javob (reply) serializer — kichikroq, nested.
    Faqat asosiy CommentSerializer ichida ishlatiladi.
    """

    user_name = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'user_name', 'user_avatar',
            'text', 'created_at'
        ]

    def get_user_name(self, obj):
        return obj.user.full_name

    def get_user_avatar(self, obj):
        """Avatar URL ni to'liq qaytaradi"""
        if obj.user.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.user.avatar.url)
        return None


class CommentSerializer(serializers.ModelSerializer):
    """
    Asosiy izoh serializer.
    replies — ichida barcha javoblar bilan keladi.
    """

    user_name = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id',
            'user_id',       # Frontend: o'z izohini bilishi uchun
            'user_name',
            'user_avatar',
            'text',
            'parent',        # None = asosiy, UUID = javob
            'replies',       # faqat asosiy izohlarda bo'ladi
            'created_at',
        ]
        # Foydalanuvchi faqat text va parent yuboradi
        read_only_fields = [
            'id', 'user_id', 'user_name', 'user_avatar',
            'replies', 'created_at'
        ]

    def get_user_id(self, obj):
        """Frontend: joriy foydalanuvchi o'z izohini aniqlash uchun"""
        return str(obj.user.id)

    def get_user_name(self, obj):
        return obj.user.full_name

    def get_user_avatar(self, obj):
        if obj.user.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.user.avatar.url)
        return None

    def get_replies(self, obj):
        """
        Faqat asosiy izohlarga (parent=None) javoblarni qo'shadi.
        Javoblar uchun bo'sh ro'yxat qaytaradi (cheksiz nested oldini olish).
        """
        if obj.parent is not None:
            return []  # Javobning javoblari yo'q (2 daraja yetarli)

        replies = obj.replies.filter(is_active=True).select_related('user')
        return ReplySerializer(replies, many=True, context=self.context).data


class CommentCreateSerializer(serializers.ModelSerializer):
    """
    Yangi izoh yaratish uchun serializer.
    Foydalanuvchi faqat: content_type, object_id, text, parent yuboradi.
    """

    class Meta:
        model = Comment
        fields = ['content_type', 'object_id', 'text', 'parent']

    def validate_content_type(self, value):
        """content_type faqat ruxsat etilgan qiymatlar bo'lishi kerak"""
        allowed = ['project', 'blog', 'tool']
        if value not in allowed:
            raise serializers.ValidationError(
                f'content_type faqat {allowed} bo\'lishi mumkin!'
            )
        return value

    def validate_text(self, value):
        """Bo'sh izoh bo'lmasin"""
        if not value.strip():
            raise serializers.ValidationError('Izoh matnini kiriting!')
        return value.strip()


class WarningSerializer(serializers.ModelSerializer):
    """
    Foydalanuvchi profilida ogohlantirishlar tarixi.
    Qaysi izoh, qaysi sabab, qachon berilgan.
    """

    comment_text = serializers.SerializerMethodField()
    given_by_name = serializers.SerializerMethodField()

    class Meta:
        model = CommentWarning
        fields = [
            'id', 'reason',
            'comment_text',   # qaysi izoh o'chirilgan
            'given_by_name',  # admin ismi
            'created_at'
        ]

    def get_comment_text(self, obj):
        """O'chirilgan izoh matni (qisqa)"""
        if obj.comment:
            return obj.comment.text[:100]
        return '[Izoh o\'chirilgan]'

    def get_given_by_name(self, obj):
        if obj.given_by:
            return obj.given_by.full_name
        return 'Admin'