"""
Configuración principal del proyecto BuildCorp - Evaluación 4 AWS
(EC2 + RDS PostgreSQL + S3 Static/Media).
"""

import os
from pathlib import Path
from django.contrib.messages import constants as messages_constants

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-qv(%_3ds&f4+tv33$$1*=j3@t&&kieiodfl2pvvmrs%+y^mi5o'

DEBUG = False
ALLOWED_HOSTS = ['*']

# Orígenes confiables CSRF con tu IP Elástica actual
CSRF_TRUSTED_ORIGINS = [
    'http://32.200.30.7:8000',
    'http://32.200.30.7',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]

# ==============================================================
# APLICACIONES INSTALADAS
# ==============================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    # Almacenamiento S3 y API REST
    'storages',
    'rest_framework',
    'drf_spectacular',

    # Aplicación principal
    'herramientas',
]

try:
    import corsheaders
    INSTALLED_APPS.insert(0, 'corsheaders')
    CORS_INSTALLED = True
except ImportError:
    CORS_INSTALLED = False

# ==============================================================
# MIDDLEWARE
# ==============================================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
]

if CORS_INSTALLED:
    MIDDLEWARE.append('corsheaders.middleware.CorsMiddleware')

MIDDLEWARE += [
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

ROOT_URLCONF = 'buildcorp.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'buildcorp.wsgi.application'

# ==============================================================
# BASE DE DATOS: AWS RDS POSTGRESQL
# ==============================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'buildcorp',
        'USER': 'postgres',
        'PASSWORD': 'TU_PASSWORD_DE_RDS',
        'HOST': 'buildcorp-db.cgej04vm7fvp.us-east-1.rds.amazonaws.com',
        'PORT': '5432',
        'OPTIONS': {
            'sslmode': 'require',
        },
    }
}

# ==============================================================
# VALIDADORES DE CONTRASEÑAS
# ==============================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==============================================================
# INTERNACIONALIZACIÓN Y ZONA HORARIA (CHILE)
# ==============================================================
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

# ==============================================================
# ARCHIVOS ESTÁTICOS Y ALMACENAMIENTO AWS S3 (VÍA IAM ROLE)
# ==============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

AWS_STORAGE_BUCKET_NAME = 'buildcorp-static-isaias2026'
AWS_S3_REGION_NAME = 'us-east-1'
AWS_DEFAULT_ACL = None
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
    },
    "staticfiles": {
        "BACKEND": "storages.backends.s3.S3StaticStorage",
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_REDIRECT_URL = 'catalogo'
LOGOUT_REDIRECT_URL = 'inicio'
LOGIN_URL = 'login'

MESSAGE_TAGS = {
    messages_constants.DEBUG: 'secondary',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'danger',
}

# ==============================================================
# CONFIGURACIÓN DJANGO REST FRAMEWORK (DRF) & SWAGGER
# ==============================================================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DATETIME_FORMAT': '%Y-%m-%d %H:%M:%S',
    'DATE_FORMAT': '%Y-%m-%d',
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'BuildCorp API REST',
    'DESCRIPTION': 'Documentación interactiva de la API REST para el sistema BuildCorp (Gestión de Maquinaria, Contratistas y Préstamos).',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': True,
    },
}