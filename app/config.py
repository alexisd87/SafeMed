"""Configuración: todos los secretos vienen de variables de entorno."""
import os
from datetime import timedelta


def _database_url():
    url = os.environ.get("DATABASE_URL", "sqlite:///safemed.db")
    # Render entrega postgresql://; SQLAlchemy con psycopg 3 necesita el dialecto explícito
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")  # obligatorio: se valida en create_app
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Sesión segura (amenaza S2)
    SESSION_COOKIE_HTTPONLY = True
    # En producción (Render, HTTPS) siempre True; solo se apaga en local con FORCE_HTTPS=false
    SESSION_COOKIE_SECURE = os.environ.get("FORCE_HTTPS", "true").lower() == "true"
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # Límite de tamaño de peticiones (amenaza D2)
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024

    # CSRF (amenaza T2)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Límite de intentos (amenaza S1/D1)
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_DEFAULT = "200 per hour"

    FORCE_HTTPS = os.environ.get("FORCE_HTTPS", "true").lower() == "true"


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "clave-solo-para-pruebas"  # NOSONAR: valor de prueba, no es un secreto real
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    FORCE_HTTPS = False
    SESSION_COOKIE_SECURE = False
