from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'code4-console-demo-secret-key'
DEBUG = True
ALLOWED_HOSTS: list[str] = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'dashboard',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'console_app.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'dashboard' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'console_app.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS: list[dict[str, str]] = []

LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'dashboard' / 'static']

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Service endpoints used by the dashboard for health checks and links.
SERVICE_ENDPOINTS = {
    'idp': {
        'name': 'IdP Server',
        'base_url': os.environ.get('CODE4_IDP_BASE', 'http://localhost:9000'),
        'check_path': os.environ.get('CODE4_IDP_CHECK', '/login/'),
    },
    'client': {
        'name': 'Client App',
        'base_url': os.environ.get('CODE4_CLIENT_BASE', 'http://localhost:9001'),
        'check_path': os.environ.get('CODE4_CLIENT_CHECK', '/'),
    },
    'resource': {
        'name': 'Resource Server',
        'base_url': os.environ.get('CODE4_RESOURCE_BASE', 'http://localhost:9002'),
        'check_path': os.environ.get('CODE4_RESOURCE_CHECK', '/api/profile'),
    },
}

# Default port for the console so it does not clash with the other services.
DEFAULT_CONSOLE_PORT = int(os.environ.get('CODE4_PORT', '9010'))
