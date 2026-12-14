"""
YESCRYPT — View Tracking Mixin
================================
Bitta foydalanuvchi bir kunda bir marta ko'rish soni hisoblanadi.
Cookie asosida — login kerak emas, anonim foydalanuvchilar uchun ham ishlaydi.

React StrictMode da useEffect 2 marta ishlaydi (development) —
shuning uchun backend cookie tekshirishi muhim.

Ishlatish:
    class BlogDetailView(ViewTrackingMixin, generics.RetrieveAPIView):
        cookie_prefix = 'blog'
"""

from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class ViewTrackingMixin:
    """
    Cookie asosida view tracking.
    Cookie nomi: <prefix>_viewed_<id>  →  blog_viewed_abc123
    Cookie 24 soat — shu vaqt ichida qayta hisob yo'q.
    """

    cookie_prefix = 'viewed'

    def track_view(self, request, instance):
        """
        Cookie yo'q bo'lsa increment_views() chaqiradi.
        True qaytarsa — response ga cookie o'rnatish kerak.
        """
        cookie_key = f'{self.cookie_prefix}_viewed_{instance.id}'
        already_viewed = request.COOKIES.get(cookie_key)

        if not already_viewed:
            try:
                instance.increment_views()
            except Exception as e:
                logger.warning(f'increment_views xatolik: {e}')
            return True   # yangi ko'rish
        return False      # allaqachon ko'rilgan

    def set_view_cookie(self, response, instance):
        """
        Response ga 24 soatlik httpOnly cookie o'rnatadi.
        """
        cookie_key = f'{self.cookie_prefix}_viewed_{instance.id}'
        expires = timezone.now() + timedelta(hours=24)
        response.set_cookie(
            cookie_key,
            value='1',
            expires=expires,
            httponly=True,
            samesite='Lax',
            secure=False,   # HTTPS da True qiling
        )
        return response