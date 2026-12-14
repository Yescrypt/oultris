"""
YESCRYPT — Django asosiy sozlamalar fayli
==========================================
Bu faylda barcha loyiha sozlamalari mavjud.
O'zgartirish uchun .env faylini tahrirlang.
"""

import os
from pathlib import Path
from datetime import timedelta

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from decouple import Csv, config  # .env dan o'qish uchun

# Loyiha ildiz papkasi
BASE_DIR = Path(__file__).resolve().parent.parent

# ===========================
# XAVFSIZLIK SOZLAMALARI
# ===========================
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
IS_VERCEL = config('VERCEL', default='') == '1'
if IS_VERCEL and DEBUG:
    raise ImproperlyConfigured('DEBUG must be disabled on Vercel.')

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())
ALLOWED_HOSTS += [
    host for env in ('VERCEL_URL', 'VERCEL_PROJECT_PRODUCTION_URL', 'VERCEL_BRANCH_URL')
    if (host := config(env, default=''))
]
CLIENT_IP_META_KEY = (
    'HTTP_X_FORWARDED_FOR' if IS_VERCEL
    else config('CLIENT_IP_META_KEY', default='REMOTE_ADDR')
)


# ===========================
# O'RNATILGAN ILOVALAR
# ===========================
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Uchinchi tomon kutubxonalar
    'rest_framework',            # REST API
    'rest_framework_simplejwt',  # JWT token
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',               # CORS (frontend bilan)
    'django_filters',            # Filter/Search
    # 'ckeditor',                  # Rich text editor (blog)
    'django_ckeditor_5',

    # Bizning ilovalar
    'apps.core',
    'apps.accounts',   # Foydalanuvchilar
    'apps.projects',   # Loyihalar
    'apps.tools',      # Security tools
    'apps.blog',       # Blog
    'apps.comments',   # Izohlar
    'apps.contact',    # Bog'lanish
]



# ===========================
# MIDDLEWARE (so'rov filtrlari)
# ===========================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Static fayllar
    'corsheaders.middleware.CorsMiddleware',        # CORS
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',    # CSRF himoya
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'


# ===========================
# MA'LUMOTLAR BAZASI (PostgreSQL)
# ===========================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='yescrypt_db'),
        'USER': config('DB_USER', default='yescrypt_user'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}
if database_url := config('DATABASE_URL', default=''):
    DATABASES['default'] = dj_database_url.parse(database_url, conn_max_age=0)
elif IS_VERCEL and DATABASES['default']['HOST'] in ('localhost', '127.0.0.1', '::1'):
    raise ImproperlyConfigured('Set DATABASE_URL or a reachable PostgreSQL host on Vercel.')

redis_url = config('REDIS_URL', default='')
if redis_url:
    CACHES = {'default': {'BACKEND': 'django.core.cache.backends.redis.RedisCache', 'LOCATION': redis_url}}
elif IS_VERCEL:
    raise ImproperlyConfigured('Set REDIS_URL for shared API rate limiting on Vercel.')


# ===========================
# PAROL HASHLASH (Argon2 — eng xavfsiz)
# ===========================
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',  # Birinchi = default
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',  # Backup
]


# ===========================
# PAROL TALABLARI
# ===========================
AUTH_PASSWORD_VALIDATORS = [
    {
        # Minimal 8 ta belgi
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8}
    },
    {
        # Foydalanuvchi ismiga o'xshash bo'lmasin
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        # Faqat raqamdan iborat bo'lmasin
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
    {
        # Keng tarqalgan parollar ro'yxatidan bo'lmasin
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
]

# Maxsus foydalanuvchi modeli
AUTH_USER_MODEL = 'accounts.User'


# CKEditor 5 sozlamalari
CKEDITOR_5_CONFIGS = {
    'default': {
        'toolbar': {
            'items': [
                'heading', '|',
                'bold', 'italic', 'underline', 'strikethrough', '|',
                'link', 'blockQuote', 'code', 'codeBlock', '|',
                'bulletedList', 'numberedList', 'todoList', '|',
                'imageUpload', 'insertTable', '|',
                'outdent', 'indent', '|',
                'highlight', 'fontColor', 'fontBackgroundColor', '|',
                'undo', 'redo',
            ],
            'shouldNotGroupWhenFull': True,
        },
        'image': {
            'toolbar': [
                'imageTextAlternative', 'imageStyle:inline',
                'imageStyle:block', 'imageStyle:side',
            ],
        },
        'table': {
            'contentToolbar': ['tableColumn', 'tableRow', 'mergeTableCells'],
        },
        'height': '400px',
        'width': '100%',
    },
    'extends': {
        'blockToolbar': [
            'paragraph', 'heading1', 'heading2', 'heading3', '|',
            'bulletedList', 'numberedList', '|',
            'blockQuote', 'imageUpload',
        ],
        'toolbar': {
            'items': [
                'heading', '|',
                'bold', 'italic', 'underline', 'strikethrough', '|',
                'link', 'blockQuote', 'code', 'codeBlock', '|',
                'bulletedList', 'numberedList', 'todoList', '|',
                'imageUpload', 'insertTable', 'mediaEmbed', '|',
                'outdent', 'indent', '|',
                'highlight', 'fontColor', 'fontBackgroundColor', 'fontSize', '|',
                'horizontalLine', 'specialCharacters', '|',
                'undo', 'redo', 'findAndReplace',
            ],
            'shouldNotGroupWhenFull': True,
        },
        'image': {
            'toolbar': [
                'imageTextAlternative', 'imageStyle:inline',
                'imageStyle:block', 'imageStyle:side', 'toggleImageCaption',
            ],
        },
        'table': {
            'contentToolbar': ['tableColumn', 'tableRow', 'mergeTableCells',
                               'tableProperties', 'tableCellProperties'],
        },
        'height': '500px',
        'width': '100%',
    },
}

CKEDITOR_5_FILE_UPLOAD_PERMISSION = 'staff'

# ===========================
# REST API SOZLAMALARI
# ===========================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (),
    'DEFAULT_PERMISSION_CLASSES': ('rest_framework.permissions.IsAuthenticatedOrReadOnly',),
    # Production da HTML renderer o'chirish
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    # Qidiruv va filter
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    # Sahifalash: har sahifada 20 ta
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,

    # Rate limiting: brute force himoyasi
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '500/day',
        'user': '1000/day',  # Ro'yxatdan o'tgan: kuniga 1000 so'rov
    },
}


# ===========================
# JWT TOKEN SOZLAMALARI
# ===========================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(
        minutes=config('ACCESS_TOKEN_LIFETIME_MINUTES', default=60, cast=int)
    ),
    'REFRESH_TOKEN_LIFETIME': timedelta(
        days=config('REFRESH_TOKEN_LIFETIME_DAYS', default=7, cast=int)
    ),
    'ROTATE_REFRESH_TOKENS': True,       # Yangi refresh token beradi
    'BLACKLIST_AFTER_ROTATION': True,    # Eski token bekor bo'ladi
    'ALGORITHM': 'HS256',
    'AUTH_HEADER_TYPES': ('Bearer',),    # Header: "Bearer <token>"
}


# ===========================
# CORS SOZLAMALARI (Frontend bilan)
# ===========================
FRONTEND_URL = config('FRONTEND_URL', default='http://localhost:5173').rstrip('/')
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default=FRONTEND_URL, cast=Csv())
if DEBUG:
    CORS_ALLOWED_ORIGINS = list(dict.fromkeys([
        *CORS_ALLOWED_ORIGINS, 'http://localhost:5173', 'http://localhost:3000',
    ]))
CORS_ALLOW_CREDENTIALS = False
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', default=FRONTEND_URL, cast=Csv())

if IS_VERCEL or config('TRUST_HTTPS_PROXY', default=False, cast=bool):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


# ===========================
# XAVFSIZLIK HEADERLARI (Production)
# ===========================
if not DEBUG:
    # HTTPS majburiy
    SECURE_SSL_REDIRECT = True
    # HSTS — brauzer faqat HTTPS ishlatsin
    SECURE_HSTS_SECONDS = 31536000  # 1 yil
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = config('SECURE_HSTS_PRELOAD', default=False, cast=bool)
    # Cookie xavfsizligi
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# ===========================
# EMAIL SOZLAMALARI
# ===========================
EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT          = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS       = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER     = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL  = config('EMAIL_HOST_USER', default='')
ADMIN_EMAIL         = config('ADMIN_EMAIL', default='')


RECAPTCHA_SITE_KEY   = config("RECAPTCHA_SITE_KEY",   default="")
RECAPTCHA_SECRET_KEY = config("RECAPTCHA_SECRET_KEY", default="")

# ===========================
# STATIC VA MEDIA FAYLLAR
# ===========================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}
if media_bucket := config('MEDIA_BUCKET', default=''):
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',
        'OPTIONS': {
            'bucket_name': media_bucket,
            'location': 'media',
            'region_name': config('AWS_S3_REGION_NAME', default=None),
            'endpoint_url': config('AWS_S3_ENDPOINT_URL', default=None),
            'file_overwrite': False,
        },
    }
elif IS_VERCEL:
    raise ImproperlyConfigured('Set MEDIA_BUCKET for persistent uploads on Vercel.')

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ===========================
# RASM VA FAYL YUKLASH SOZLAMALARI
# ===========================
# Maksimal yuklash o'lchami: 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# Ruxsat etilgan rasm kengaytmalari
ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp']


# ===========================
# TIL VA VAQT MINTAQASI
# ===========================
LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True


# ===========================
# DEFAULT PRIMARY KEY TURI
# ===========================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
# Eslatma: Har bir modelda UUID primary key alohida belgilanadi
# ===========================
# RATELIMIT (Reverse proxy uchun)
# ===========================
RATELIMIT_IP_META_KEY = CLIENT_IP_META_KEY
RATELIMIT_FAIL_OPEN = False