from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("api/profile", views.profile, name="profile"),
    path("api/admin", views.admin_data, name="admin_data"),
    path("ui/check", views.ui_check, name="check"),
    path("ui/401", views.unauthorized_page, name="unauthorized"),
    path("ui/403", views.forbidden_page, name="forbidden"),
]
