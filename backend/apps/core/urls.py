from django.urls import path

from .views import SiteSettingsView, SocialLinkListView

app_name = 'core'

urlpatterns = [
    path('settings/', SiteSettingsView.as_view(), name='settings'),
    path('socials/', SocialLinkListView.as_view(), name='socials'),
]
