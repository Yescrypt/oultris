from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SiteSettings, SocialLink
from .serializers import SiteSettingsSerializer, SocialLinkSerializer


class SiteSettingsView(APIView):
    def get(self, request):
        site_settings = SiteSettings.objects.filter(pk=1).first() or SiteSettings()
        return Response(SiteSettingsSerializer(site_settings).data)


class SocialLinkListView(generics.ListAPIView):
    queryset = SocialLink.objects.filter(is_active=True).order_by('order')
    serializer_class = SocialLinkSerializer
    pagination_class = None
