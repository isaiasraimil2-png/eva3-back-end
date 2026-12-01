"""
Configuración principal del proyecto BuildCorp.
Compatible con:
- Evaluación 3: Despliegue en AWS EC2 monolítico / SQLite / PostgreSQL local.
- Evaluación 4: Arquitectura desacoplada en AWS (EC2 Frontend, EC2 Backend DRF,
  RDS PostgreSQL, S3 Static/Glacier, API Gateway y Lambda con SNS).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Directorio base del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar variables desde archivo .env con python-dotenv
load_dotenv(BASE_DIR / '.env')

# Cargar variables desde archivo .env si existe (opcional)
env_file = BASE_DIR / '.env'
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                os.environ.setdefault(key.strip(), val.strip())

# Clave secreta (lee de variable de entorno o usa una por defecto para dev)
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-qv(%_3ds&f4+tv33$$1*=j3@t&&kieiodfl2pvvmrs%+y^mi5o'
)

# Modo debug (True en desarrollo, False en producción real)
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# Hosts permitidos: en EC2 o API Gateway se puede pasar la IP pública o '*'
DEBUG = False
ALLOWED_HOSTS = ['*']

# Orígenes confiables CSRF (necesario en Django 4+ para peticiones POST desde AWS EC2)
CSRF_TRUSTED_ORIGINS = [
    'http://52.90.145.97:8000',
    'http://52.90.145.97',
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

    # Django REST Framework (Evaluación 3 & 4)
    'rest_framework',
    # Documentación interactiva Swagger / OpenAPI
    'drf_spectacular',

    # Nuestra aplicación del dominio
    'herramientas',
]

# Agregar django-cors-headers solo si está disponible en el entorno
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

# Configuración CORS (para consumo desde Frontend React en EC2 o API Gateway)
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
# BASE DE DATOS: DUAL (PostgreSQL AWS RDS / SQLite local)
# ==============================================================
DB_ENGINE = os.environ.get('DB_ENGINE', '')
DB_HOST = os.environ.get('DB_HOST', '')

if DB_ENGINE == 'postgresql' or DB_HOST:
    # Conexión a AWS RDS PostgreSQL o PostgreSQL local
    DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'postgres',
        'USER': 'postgres.yevcrbiturglwyxrluzf',
        'PASSWORD': 'BuildCorp_2026!Eva3',
        'HOST': 'aws-1-us-east-1.pooler.supabase.com',
        'PORT': '5432',
        'OPTIONS': {
            'sslmode': 'require',
        },
    }
}
else:
    # Conexión por defecto para desarrollo local sin PostgreSQL
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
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
# ARCHIVOS ESTÁTICOS Y ALMACENAMIENTO AWS S3
# ==============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Configuración AWS S3 (si USE_S3 está activo en .env)
USE_S3 = os.environ.get('USE_S3', 'False') == 'True'
if USE_S3:
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME', 'buildcorp-static-inacap')
    AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'us-east-1')
    AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
    STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/static/'

# Clave primaria por defecto
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Redirecciones de autenticación
LOGIN_REDIRECT_URL = 'catalogo'
LOGOUT_REDIRECT_URL = 'inicio'
LOGIN_URL = 'login'

# ==============================================================
# INTEGRACIÓN DE MENSAJES CON BOOTSTRAP 5
# ==============================================================
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG: 'secondary',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'danger',
}

# ==============================================================
# CONFIGURACIÓN DJANGO REST FRAMEWORK (DRF)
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

# ==============================================================
# CONFIGURACIÓN SWAGGER / OPENAPI (drf-spectacular)
# ==============================================================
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
# --- CONFIGURACIÓN AMAZON S3 ---
AWS_STORAGE_BUCKET_NAME = 'EL-NOMBRE-DE-TU-BUCKET'
AWS_S3_REGION_NAME = 'us-east-1'
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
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

STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/static/'