"""
Configuração do projeto Django "labcd" (ABD — Lab CD).

Os dados de acesso à base de dados ficam no ficheiro .env (copiar de .env.example).
Este projeto NÃO cria tabelas: a base de dados é criada pelo sql/script_completo.sql
e o Django só a usa (todos os models têm managed = False).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# lê o ficheiro web/.env
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "so-para-desenvolvimento-trocar-em-producao")
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


# Aplicações: as do Django que usamos + as nossas 5 (uma por área do projeto)
INSTALLED_APPS = [
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "contas",       # utilizadores, cargos e login
    "clientes",     # clínicas e pedidos de alteração de dados
    "ordens",       # ordens de trabalho e estados
    "producao",     # tipos de trabalho, trabalhos e etapas
    "comunicacao",  # notificações, comentários, ficheiros e auditoria
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "labcd.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # templates partilhados (base.html, inicio.html)
        "DIRS": [BASE_DIR / "templates"],
        # cada app tem os seus templates em <app>/templates/<app>/
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
                "labcd.sessao.utilizador_na_sessao",
            ],
        },
    },
]

WSGI_APPLICATION = "labcd.wsgi.application"


# Base de dados PostgreSQL (criada com sql/script_completo.sql)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "abd_lab_cd"),
        "USER": os.environ.get("DB_USER", "postgres"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}

# A sessão (quem tem o login feito) fica num cookie assinado, e não numa tabela.
# Assim não é preciso correr "migrate" nem criar tabelas do Django na nossa BD.
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"


LANGUAGE_CODE = "pt-pt"
TIME_ZONE = "Europe/Lisbon"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
