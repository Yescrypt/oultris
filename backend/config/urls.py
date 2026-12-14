"""Public routes for the Oultris portfolio."""

from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('api/v1/', include([
        path('core/', include('apps.core.urls')),
        path('projects/', include('apps.projects.urls')),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
