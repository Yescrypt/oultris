"""
YESCRYPT — Comments views (API endpoint'lar)
=============================================
Izohlar tizimi — blog, project, tools uchun universal.
Telegram uslubida reply bilan.
Admin moderatsiya: o'chirish, ogohlantirish, bloklash.

Endpointlar:
  GET  /api/v1/comments/?content_type=blog&object_id=<uuid>
  POST /api/v1/comments/
  DELETE /api/v1/comments/<uuid>/
  POST /api/v1/comments/<uuid>/warn/
  POST /api/v1/comments/unblock/<user_uuid>/
  GET  /api/v1/comments/my-warnings/
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Comment, CommentWarning
from .serializers import (
    CommentSerializer,
    CommentCreateSerializer,
    WarningSerializer,
)
from apps.accounts.models import User


class CommentListView(generics.ListAPIView):
    """
    Biror element izohlarini olish.
    GET /api/v1/comments/?content_type=blog&object_id=<uuid>

    MUHIM: faqat parent=None (asosiy izohlar) qaytariladi.
    Replylar esa CommentSerializer.get_replies() orqali nested keladi.
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  # Pagination o'chirilgan — hammasi bir yo'la keladi

    def get_queryset(self):
        content_type = self.request.query_params.get('content_type')
        object_id = self.request.query_params.get('object_id')

        if not content_type or not object_id:
            return Comment.objects.none()

        # Faqat asosiy izohlar — replylar nested keladi serializer ichida
        return Comment.objects.filter(
            content_type=content_type,
            object_id=object_id,
            is_active=True,
            parent=None  # ← faqat asosiy izohlar
        ).select_related('user').prefetch_related(
            'replies__user'  # ← replylarni ham oldindan load qiladi
        ).order_by('created_at')

    def get_serializer_context(self):
        return {'request': self.request}


class CommentCreateView(generics.CreateAPIView):
    """
    Yangi izoh yoki reply yozish.
    POST /api/v1/comments/
    Body: {content_type, object_id, text, parent(ixtiyoriy)}

    parent berilsa — reply bo'ladi.
    parent berilmasa — asosiy izoh bo'ladi.
    """

    serializer_class = CommentCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        # Bloklangan foydalanuvchi tekshiruvi
        if request.user.is_comment_blocked:
            return Response(
                {
                    'error': 'Siz 3 ta ogohlantirish olgansiz.',
                    'detail': 'Izoh yozish huquqingiz bloklangan. Admin bilan boglanining.',
                    'warning_count': request.user.warning_count,
                },
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save(user=request.user)

        # Javobda to'liq serializer
        full_serializer = CommentSerializer(comment, context={'request': request})
        return Response(full_serializer.data, status=status.HTTP_201_CREATED)


class CommentDeleteView(APIView):
    """
    Izohni o'chirish (soft delete).
    DELETE /api/v1/comments/<uuid>/

    Qoidalar:
    - Foydalanuvchi FAQAT O'Z izohini o'chira oladi
    - Admin ISTALGAN izohni o'chira oladi
    - Boshqa foydalanuvchilarning izohi o'chira OLMAYDI
    """

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            comment = Comment.objects.get(id=pk, is_active=True)
        except Comment.DoesNotExist:
            return Response({'error': 'Izoh topilmadi!'}, status=status.HTTP_404_NOT_FOUND)

        # ✅ UUID bilan to'g'ri taqqoslash
        is_owner = str(comment.user_id) == str(request.user.id)
        is_admin = getattr(request.user, 'is_admin', False) or request.user.is_staff or request.user.is_superuser

        # ❌ Na owner, na admin — ruxsat yo'q
        if not is_owner and not is_admin:
            return Response(
                {'error': 'Siz faqat o\'z izohingizni o\'chira olasiz!'},
                status=status.HTTP_403_FORBIDDEN
            )

        reason = request.data.get('reason', '')
        comment.is_active = False
        comment.deleted_reason = reason
        comment.save(update_fields=['is_active', 'deleted_reason'])

        # Replylarni ham yashirish (faqat admin o'chirganda)
        if is_admin:
            comment.replies.filter(is_active=True).update(is_active=False)

        return Response({'message': 'Izoh o\'chirildi!'})


class GiveWarningView(APIView):
    """
    Foydalanuvchiga ogohlantirish berish.
    POST /api/v1/comments/<uuid>/warn/
    Faqat admin. 3 ta = blok.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        if not (getattr(request.user, 'is_admin', False) or request.user.is_staff or request.user.is_superuser):
            return Response({'error': 'Faqat admin!'}, status=status.HTTP_403_FORBIDDEN)

        try:
            comment = Comment.objects.get(id=pk)
        except Comment.DoesNotExist:
            return Response({'error': 'Izoh topilmadi!'}, status=status.HTTP_404_NOT_FOUND)

        reason = request.data.get('reason', 'Qoidabuzarlik')
        target_user = comment.user

        CommentWarning.objects.create(
            user=target_user,
            comment=comment,
            reason=reason,
            given_by=request.user
        )

        target_user.add_warning()  # 3 taga yetsa avtomatik bloklanadi

        return Response({
            'message': f'{target_user.full_name} ga ogohlantirish berildi.',
            'warning_count': target_user.warning_count,
            'is_blocked': target_user.is_comment_blocked,
        })


class UnblockUserView(APIView):
    """
    Foydalanuvchini blokdan chiqarish.
    POST /api/v1/comments/unblock/<user_uuid>/
    Faqat admin.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, user_id):
        if not (getattr(request.user, 'is_admin', False) or request.user.is_staff or request.user.is_superuser):
            return Response({'error': 'Faqat admin!'}, status=status.HTTP_403_FORBIDDEN)

        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'Foydalanuvchi topilmadi!'}, status=status.HTTP_404_NOT_FOUND)

        target_user.unblock_comments()

        return Response({
            'message': f'{target_user.full_name} blokdan chiqarildi!',
            'is_comment_blocked': False,
        })


class MyWarningsView(generics.ListAPIView):
    """
    O'z ogohlantirishlarim tarixi.
    GET /api/v1/comments/my-warnings/
    Profil sahifasida ko'rsatiladi.
    """

    serializer_class = WarningSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CommentWarning.objects.filter(
            user=self.request.user
        ).select_related('comment', 'given_by').order_by('-created_at')