import re
from datetime import datetime, timedelta

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db, limiter
from app.models import Appointment, User
from app.security import hash_password

PWD = "ClaveDePrueba123"  # NOSONAR: contraseña de prueba de usuarios ficticios


@pytest.fixture
def app():
    app = create_app(TestConfig)
    limiter.reset()
    with app.app_context():
        users = {
            "p1": User(email="p1@safemed.example.com", full_name="Paciente Uno", role="patient", password_hash=hash_password(PWD)),
            "p2": User(email="p2@safemed.example.com", full_name="Paciente Dos", role="patient", password_hash=hash_password(PWD)),
            "d1": User(email="d1@safemed.example.com", full_name="Medico Uno", role="doctor", password_hash=hash_password(PWD)),
            "d2": User(email="d2@safemed.example.com", full_name="Medico Dos", role="doctor", password_hash=hash_password(PWD)),
            "a1": User(email="a1@safemed.example.com", full_name="Admin Uno", role="admin", password_hash=hash_password(PWD)),
        }
        db.session.add_all(users.values())
        db.session.flush()
        when = datetime.now() + timedelta(days=2)
        db.session.add_all([
            Appointment(id=1, patient_id=users["p1"].id, doctor_id=users["d1"].id, scheduled_for=when, reason="Cita de p1"),
            Appointment(id=2, patient_id=users["p2"].id, doctor_id=users["d2"].id, scheduled_for=when, reason="Cita de p2"),
        ])
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()


def csrf_from(html):
    m = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html) or \
        re.search(r'name="csrf_token" value="([^"]+)"', html)
    return m.group(1)


def login(client, email, password=PWD):
    page = client.get("/login").get_data(as_text=True)
    return client.post("/login", data={"email": email, "password": password,
                                       "csrf_token": csrf_from(page)})
