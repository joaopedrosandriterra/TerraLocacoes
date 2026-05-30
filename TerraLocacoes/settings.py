"""
Terra Locações — settings.py
Django 5.x | Python 3.12+
Seguro para desenvolvimento e produção via variável ENV
"""

from pathlib import Path
from decouple import config, Csv
import os

# ============================================================
# CAMINHOS BASE
# ============================================================
BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# SEGREDOS E AMBIENTE
# Leia do arquivo .env — nunca coloque valores reais aqui
# ============================================================
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv())

# ============================================================
# APLICAÇÕES INSTALADAS
# ============================================================
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',   # Filtros: intcomma, naturaltime, etc.
]

THIRD_PARTY_APPS = [
    # Tailwind CSS
    'tailwind',
    'theme',                     # App gerado pelo django-tailwind

    # Autenticação avançada
    'allauth',
    'allauth.account',
    'allauth.mfa',               # Autenticação de dois fatores

    # Formulários e UI
    'crispy_forms',
    'crispy_tailwind',
    'widget_tweaks',
    'django_filters',
    'django_tables2',

    # Segurança
    'axes',                      # Bloqueio por tentativas de login

    # Auditoria
    'auditlog',
    'simple_history',

    # Tarefas assíncronas
    'django_celery_beat',
    'django_celery_results',

    # Utilitários
    'django_extensions',
    'storages',
]

LOCAL_APPS = [
    'apps.usuarios',
    'apps.clientes',
    'apps.equipamentos',
    'apps.ordens_servico',
    'apps.financeiro',
    'apps.relatorios',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ============================================================
# MIDDLEWARE
# (ordem importa — axes deve vir após AuthenticationMiddleware)
# ============================================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',     # Arquivos estáticos em prod
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',      # Internacionalização
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',   # django-allauth
    'axes.middleware.AxesMiddleware',                 # Bloqueio de IPs
    'auditlog.middleware.AuditlogMiddleware',         # Log de ações
    'simple_history.middleware.HistoryRequestMiddleware',
]

# Debug toolbar apenas em desenvolvimento
if DEBUG:
    INSTALLED_APPS += ['debug_toolbar']
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')
    INTERNAL_IPS = ['127.0.0.1']

ROOT_URLCONF = 'terra_locacoes.urls'

# ============================================================
# TEMPLATES
# ============================================================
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
                'django.template.context_processors.i18n',
            ],
        },
    },
]

WSGI_APPLICATION = 'terra_locacoes.wsgi.application'

# ============================================================
# BANCO DE DADOS — PostgreSQL
# ============================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME':     config('DB_NAME'),
        'USER':     config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST':     config('DB_HOST', default='localhost'),
        'PORT':     config('DB_PORT', default='5432'),
        'OPTIONS': {
            'connect_timeout': 10,
            'options': '-c search_path=terra_locacoes,public',
        },
        'CONN_MAX_AGE': 60,  # Reutilizar conexões por 60s
    }
}

# ============================================================
# MODELO DE USUÁRIO CUSTOMIZADO
# ============================================================
AUTH_USER_MODEL = 'usuarios.Usuario'

# ============================================================
# VALIDADORES DE SENHA
# ============================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 10}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Usar Argon2 como algoritmo de hash (mais seguro que pbkdf2)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',    # Fallback
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
]

# ============================================================
# BACKENDS DE AUTENTICAÇÃO
# ============================================================
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',   # Deve ser o primeiro
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# ============================================================
# DJANGO-ALLAUTH — Login, Cadastro, 2FA
# ============================================================
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = 'mandatory'      # E-mail obrigatório para ativar conta
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
ACCOUNT_USERNAME_REQUIRED = False             # Login por e-mail, sem username
ACCOUNT_AUTHENTICATION_METHOD = 'email'
ACCOUNT_SESSION_REMEMBER = True
ACCOUNT_LOGOUT_ON_GET = False
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_MAX_EMAIL_ADDRESSES = 2
ACCOUNT_RATE_LIMITS = {
    'login_failed': '5/5m',                  # 5 tentativas por 5 minutos
}
LOGIN_URL = '/conta/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/conta/login/'

# MFA (2FA) — requer django-allauth[mfa]
MFA_TOTP_ISSUER = 'Terra Locações'
MFA_TOTP_PERIOD = 30

# ============================================================
# DJANGO-AXES — Bloqueio por tentativas de login
# ============================================================
AXES_FAILURE_LIMIT = 5               # Bloqueia após 5 tentativas
AXES_COOLOFF_TIME = 1                # Tempo de bloqueio: 1 hora
AXES_LOCK_OUT_AT_FAILURE = True
AXES_LOCKOUT_CALLABLE = 'apps.usuarios.views.lockout_response'
AXES_RESET_ON_SUCCESS = True
AXES_ENABLE_ACCESS_FAILURE_LOG = True

# ============================================================
# INTERNACIONALIZAÇÃO — Português Brasil
# ============================================================
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_L10N = True
USE_TZ = True

LOCALE_PATHS = [BASE_DIR / 'locale']

# ============================================================
# ARQUIVOS ESTÁTICOS E MEDIA
# ============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Organização dos uploads por tipo
MEDIA_CLIENTES     = 'clientes/'
MEDIA_EQUIPAMENTOS = 'equipamentos/'
MEDIA_DOCUMENTOS   = 'documentos/'
MEDIA_OS           = 'ordens_servico/'

# ============================================================
# TAILWIND CSS
# ============================================================
TAILWIND_APP_NAME = 'theme'
NPM_BIN_PATH = config('NPM_BIN_PATH', default='/usr/bin/npm')
CRISPY_ALLOWED_TEMPLATE_PACKS = 'tailwind'
CRISPY_TEMPLATE_PACK = 'tailwind'

# ============================================================
# E-MAIL
# ============================================================
EMAIL_BACKEND = config(
    'EMAIL_BACKEND',
    default='django.core.mail.backends.console.EmailBackend'  # Console em dev
)
EMAIL_HOST        = config('EMAIL_HOST',     default='smtp.gmail.com')
EMAIL_PORT        = config('EMAIL_PORT',     default=587, cast=int)
EMAIL_USE_TLS     = config('EMAIL_USE_TLS',  default=True, cast=bool)
EMAIL_HOST_USER   = config('EMAIL_HOST_USER',    default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Terra Locações <noreply@terralocacoes.com.br>')
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# ============================================================
# CELERY — Tarefas assíncronas (alertas de vencimento, e-mails)
# ============================================================
CELERY_BROKER_URL         = config('REDIS_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND     = 'django-db'
CELERY_CACHE_BACKEND      = 'django-cache'
CELERY_TIMEZONE           = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_BEAT_SCHEDULER     = 'django_celery_beat.schedulers.DatabaseScheduler'
CELERY_TASK_SERIALIZER    = 'json'
CELERY_RESULT_SERIALIZER  = 'json'
CELERY_ACCEPT_CONTENT     = ['json']

# ============================================================
# CACHE — Redis
# ============================================================
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': config('REDIS_URL', default='redis://localhost:6379/1'),
        'OPTIONS': {'socket_connect_timeout': 5},
    }
}

# ============================================================
# SESSÕES
# ============================================================
SESSION_ENGINE         = 'django.contrib.sessions.backends.cached_db'
SESSION_COOKIE_SECURE  = not DEBUG        # HTTPS obrigatório em produção
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE     = 28800            # 8 horas
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ============================================================
# AUDITORIA — django-auditlog e django-simple-history
# ============================================================
AUDITLOG_INCLUDE_ALL_MODELS = False       # Registre apenas os modelos decorados
AUDITLOG_EXCLUDE_TRACKING_FIELDS = ('created_at', 'updated_at')
SIMPLE_HISTORY_REVERT_DISABLED = False
SIMPLE_HISTORY_HISTORY_ID_USE_UUID = True

# ============================================================
# SEGURANÇA — Cabeçalhos HTTP (produção)
# ============================================================
if not DEBUG:
    # HTTPS
    SECURE_SSL_REDIRECT              = True
    SECURE_HSTS_SECONDS              = 31536000   # 1 ano
    SECURE_HSTS_INCLUDE_SUBDOMAINS   = True
    SECURE_HSTS_PRELOAD              = True
    SECURE_PROXY_SSL_HEADER          = ('HTTP_X_FORWARDED_PROTO', 'https')

    # Cookies
    CSRF_COOKIE_SECURE               = True
    CSRF_COOKIE_HTTPONLY             = True
    CSRF_COOKIE_SAMESITE             = 'Strict'
    SESSION_COOKIE_SECURE            = True

    # Navegador
    SECURE_BROWSER_XSS_FILTER        = True
    SECURE_CONTENT_TYPE_NOSNIFF      = True
    X_FRAME_OPTIONS                  = 'DENY'
    SECURE_REFERRER_POLICY           = 'strict-origin-when-cross-origin'

    # Content Security Policy (django-csp)
    CSP_DEFAULT_SRC = ("'self'",)
    CSP_SCRIPT_SRC  = ("'self'", "'unsafe-inline'", "cdn.jsdelivr.net")
    CSP_STYLE_SRC   = ("'self'", "'unsafe-inline'", "fonts.googleapis.com")
    CSP_FONT_SRC    = ("'self'", "fonts.gstatic.com")
    CSP_IMG_SRC     = ("'self'", "data:", "blob:")

# ============================================================
# CONFIGURAÇÕES DOS APPS DO SISTEMA
# ============================================================

# Localização monetária brasileira
TERRA_MOEDA      = 'BRL'
TERRA_MOEDA_SIMBOLO = 'R$'

# Numeração automática de OS
OS_PREFIXO       = 'OS'         # Ex: OS-2024-0001
OS_DIGITOS       = 4            # Zeros à esquerda

# Upload de arquivos
MAX_UPLOAD_SIZE  = 10 * 1024 * 1024   # 10 MB
ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']
ALLOWED_DOC_TYPES   = ['application/pdf']

# Vencimento: dias de antecedência para alerta
ALERTA_VENCIMENTO_DIAS = 3

# ============================================================
# CHAVE PRIMÁRIA PADRÃO
# ============================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'