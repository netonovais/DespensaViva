"""
Configurações do projeto Despensa Viva.

Valores sensíveis ou que mudam de um computador para outro são lidos de
variáveis de ambiente (os.environ). Se a variável não existir, usamos o
valor padrão, que serve para rodar no computador local.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Variáveis de ambiente -------------------------------------------------
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'chave-somente-para-desenvolvimento-local')
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if o]

# Identificação enviada à Open Food Facts (ela pede nome do app + contato)
OFF_USER_AGENT = os.environ.get('OFF_USER_AGENT', 'DespensaViva/1.0 (netonovais@sempreceub.com)')

# --- Aplicativos ------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',             # API REST
    'rest_framework.authtoken',   # autenticação por token
    'drf_spectacular',            # documentação OpenAPI / Swagger
    'estoque',                    # o site (models, telas, relatório)
    'api',                        # a API REST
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

ROOT_URLCONF = 'despensa_viva.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],   # templates ficam na pasta templates/
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'despensa_viva.wsgi.application'

# --- Banco de dados (SQLite: um arquivo db.sqlite3 na pasta do projeto) -----
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --- Idioma e fuso horário (datas no formato dd/mm/aaaa) --------------------
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True

# --- Arquivos estáticos (CSS, imagens, Bootstrap) ----------------------------
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# --- Login ------------------------------------------------------------------
LOGIN_URL = 'login'            # para onde mandar quem não está logado
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'

# --- API REST ---------------------------------------------------------------
REST_FRAMEWORK = {
    # a API exige token em todas as rotas (exceto a que gera o token)
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.TokenAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    # paginação das listas (20 por página; ?page_size= até 100)
    'DEFAULT_PAGINATION_CLASS': 'api.paginacao.Paginacao',
    # limite de uso: 300 requisições por minuto por usuário
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.UserRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'user': '300/min'},
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'Despensa Viva API',
    'DESCRIPTION': 'API REST do controle de despensa: locais, produtos, itens com validade, '
                   'movimentações e resumo.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}
