"""Contraseñas con Argon2id, control de acceso por rol y auditoría."""
from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from flask import abort, request
from flask_login import current_user

from .extensions import db
from .logging_conf import log_event
from .models import AuditLog

ph = PasswordHasher()  # Argon2id por defecto (RFC 9106)
DUMMY_HASH = ph.hash("usuario-inexistente")  # iguala el tiempo de respuesta (amenaza I4)


def hash_password(plain):
    return ph.hash(plain)


def verify_password(stored_hash, plain):
    try:
        return ph.verify(stored_hash, plain)
    except (VerificationError, InvalidHashError):
        return False


def role_required(*roles):
    """Autorización en el servidor por rol (amenaza E1)."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                log_event("access_denied", 30, user_id=current_user.id,
                          ip=request.remote_addr, path=request.path)
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


def audit(action, target=None):
    db.session.add(AuditLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action, target=target, ip=request.remote_addr))
