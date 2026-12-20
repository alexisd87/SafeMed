"""Carga datos 100 % FICTICIOS. Las contraseñas salen de variables de entorno
o se generan al azar y se imprimen una sola vez (nunca quedan en el código)."""
import os
import secrets
from datetime import datetime, timedelta

from dotenv import load_dotenv

load_dotenv()  # en local toma SECRET_KEY y DATABASE_URL del archivo .env

from app import create_app
from app.extensions import db
from app.models import Appointment, User
from app.security import hash_password

MEDICO1_EMAIL = "medico1@safemed.example.com"
PACIENTE2_EMAIL = "paciente2@safemed.example.com"

USERS = [
    ("admin@safemed.example.com", "Ana Admin Ficticia", "admin", "SEED_ADMIN_PASSWORD"),
    (MEDICO1_EMAIL, "Dr. Carlos Prueba", "doctor", "SEED_DOCTOR_PASSWORD"),
    ("medico2@safemed.example.com", "Dra. Elena Demo", "doctor", "SEED_DOCTOR_PASSWORD"),
    ("paciente1@safemed.example.com", "Luis Ficticio", "patient", "SEED_PATIENT_PASSWORD"),
    (PACIENTE2_EMAIL, "María Ejemplo", "patient", "SEED_PATIENT_PASSWORD"),
]


def _password(env_name, cache):
    if env_name not in cache:
        cache[env_name] = os.environ.get(env_name) or secrets.token_urlsafe(12) + "Aa1"
    return cache[env_name]


def run():
    app = create_app()
    cache = {}
    with app.app_context():
        if db.session.execute(db.select(User.id)).first():
            print("La base ya tiene datos; no se carga nada.")
            return
        created = {}
        for email, name, role, env_name in USERS:
            user = User(email=email, full_name=name, role=role,
                        password_hash=hash_password(_password(env_name, cache)))
            db.session.add(user)
            created[email] = user
        db.session.flush()
        now = datetime.now().replace(minute=0, second=0, microsecond=0)
        db.session.add_all([
            Appointment(patient_id=created["paciente1@safemed.example.com"].id,
                        doctor_id=created[MEDICO1_EMAIL].id,
                        scheduled_for=now + timedelta(days=2, hours=1), reason="Control general"),
            Appointment(patient_id=created[PACIENTE2_EMAIL].id,
                        doctor_id=created[MEDICO1_EMAIL].id,
                        scheduled_for=now + timedelta(days=3, hours=2), reason="Dolor de cabeza"),
            Appointment(patient_id=created[PACIENTE2_EMAIL].id,
                        doctor_id=created["medico2@safemed.example.com"].id,
                        scheduled_for=now + timedelta(days=5), reason="Chequeo anual"),
        ])
        db.session.commit()
        print("Datos ficticios cargados. Contraseñas (anótelas, no se vuelven a mostrar):")
        for env_name, value in cache.items():
            shown = "(tomada de la variable de entorno)" if os.environ.get(env_name) else value
            print(f"  {env_name}: {shown}")


if __name__ == "__main__":
    run()
