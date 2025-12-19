from django.apps import AppRegistryNotReady, AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sso_resource.core'

    def ready(self):
        try:
            from django.contrib import admin  # noqa: F401
        except AppRegistryNotReady:
            pass
