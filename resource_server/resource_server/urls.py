from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/profile', views.profile_api, name='profile_api'),
    path('api/admin', views.admin_api, name='admin_api'),
    path('ui/check', views.ui_check, name='ui_check'),
    path('ui/401', views.ui_401, name='ui_401'),
    path('ui/403', views.ui_403, name='ui_403'),
]
