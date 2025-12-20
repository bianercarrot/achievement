from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('token/', views.token_issue_view, name='token_issue'),
    path('logout/', views.logout_view, name='logout'),
]
