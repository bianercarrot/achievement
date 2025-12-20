from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('login/', views.start_login, name='start_login'),
    path('callback/', views.login_callback, name='login_callback'),
    path('logout/', views.logout_view, name='logout'),
    path('resource/profile/', views.call_profile, name='resource_profile'),
    path('resource/admin/', views.call_admin, name='resource_admin'),
    path('resource/check/', views.call_check, name='resource_check'),
]
