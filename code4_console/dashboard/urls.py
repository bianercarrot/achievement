from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/health/', views.health_status, name='dashboard_health'),
    path('api/proxy/', views.proxy_api, name='dashboard_proxy'),
    path('api/decode/', views.decode_jwt_parts, name='dashboard_decode'),
]
