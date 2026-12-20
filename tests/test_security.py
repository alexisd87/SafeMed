from app.extensions import db
from app.models import Appointment, User
from conftest import csrf_from, login
import pytest
from app import create_app


def test_password_stored_with_argon2id(app):
    with app.app_context():
        user = db.session.execute(db.select(User).filter_by(email="p1@safemed.example.com")).scalar_one()
        assert user.password_hash.startswith("$argon2id$")


def test_login_ok_and_session_cookie_flags(client):
    resp = login(client, "p1@safemed.example.com")
    assert resp.status_code == 302
    cookie = resp.headers.get("Set-Cookie", "")
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie


def test_generic_error_does_not_reveal_user(client):
    a = login(client, "p1@safemed.example.com", "Incorrecta123").get_data(as_text=True)
    b = login(client, "noexiste@safemed.example.com", "Incorrecta123").get_data(as_text=True)
    assert "Credenciales inválidas." in a
    assert "Credenciales inválidas." in b


def test_rate_limit_blocks_sixth_attempt(client):
    codes = [login(client, "p1@safemed.example.com", "Incorrecta123").status_code for _ in range(6)]
    assert codes[:5] == [200] * 5
    assert codes[5] == 429


def test_idor_patient_cannot_see_other_appointment(client):
    login(client, "p1@safemed.example.com")
    assert client.get("/citas/1").status_code == 200
    assert client.get("/citas/2").status_code == 404  # cita de p2


def test_idor_patient_cannot_cancel_other_appointment(client, app):
    login(client, "p1@safemed.example.com")
    token = csrf_from(client.get("/citas/1").get_data(as_text=True))
    assert client.post("/citas/2/cancelar", data={"csrf_token": token}).status_code == 404
    with app.app_context():
        assert db.session.get(Appointment, 2).status == "programada"


def test_doctor_cannot_read_notes_of_other_doctor(client):
    login(client, "d1@safemed.example.com")
    assert client.get("/medico/citas/1").status_code == 200
    assert client.get("/medico/citas/2").status_code == 404


def test_patient_cannot_access_admin(client):
    login(client, "p1@safemed.example.com")
    assert client.get("/admin/usuarios").status_code == 403


def test_anonymous_redirected_to_login(client):
    resp = client.get("/citas/")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_post_without_csrf_is_rejected(client):
    login(client, "p1@safemed.example.com")
    assert client.post("/citas/1/cancelar", data={}).status_code == 400


def test_register_ignores_role_field(client, app):
    page = client.get("/register").get_data(as_text=True)
    client.post("/register", data={"full_name": "Nuevo Paciente", "email": "nuevo@safemed.example.com",
                                   "password": "ClaveSegura123", "confirm": "ClaveSegura123",
                                   "role": "admin", "csrf_token": csrf_from(page)})
    with app.app_context():
        user = db.session.execute(db.select(User).filter_by(email="nuevo@safemed.example.com")).scalar_one()
        assert user.role == "patient"


def test_logout_invalidates_session(client):
    login(client, "p1@safemed.example.com")
    token = csrf_from(client.get("/citas/").get_data(as_text=True))
    client.post("/logout", data={"csrf_token": token})
    assert client.get("/citas/").status_code == 302


def test_security_headers_present(client):
    resp = client.get("/login")
    for header in ("Content-Security-Policy", "X-Frame-Options", "X-Content-Type-Options"):
        assert header in resp.headers


def test_errors_do_not_leak_details(client):
    body = client.get("/no-existe").get_data(as_text=True)
    assert "Traceback" not in body
    assert "Página no encontrada" in body


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_xss_is_escaped_in_notes(client):
    login(client, "d1@safemed.example.com")
    token = csrf_from(client.get("/medico/citas/1").get_data(as_text=True))
    client.post("/medico/citas/1", data={"content": "<script>alert(1)</script>", "csrf_token": token})
    body = client.get("/medico/citas/1").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_session_cleared_on_login(client):
    with client.session_transaction() as session:
        session["old_session"] = "test"

    resp = login(client, "p1@safemed.example.com")
    assert resp.status_code == 302

    with client.session_transaction() as session:
        assert "old_session" not in session
        assert "_user_id" in session


def test_invalid_registration_rejected(client, app):
    page = client.get("/register").get_data(as_text=True)

    client.post("/register", data={
        "full_name": "Paciente Prueba",
        "email": "invalido@safemed.example.com",
        "password": "123",
        "confirm": "123",
        "csrf_token": csrf_from(page)
    })

    with app.app_context():
        user = db.session.execute(
            db.select(User).filter_by(
                email="invalido@safemed.example.com"
            )
        ).scalar_one_or_none()

        assert user is None


def test_sql_injection_rejected(client):
    resp = login(
        client,
        "p1@safemed.example.com' OR '1'='1",
        "Incorrecta123"
    )

    assert resp.status_code == 200

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_missing_secret_key_rejected():
    class MissingSecretConfig:
        TESTING = False
        SECRET_KEY = None
        SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app(MissingSecretConfig)


def test_missing_secret_key_rejected():
    class MissingSecretConfig:
        TESTING = False
        SECRET_KEY = None
        SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app(MissingSecretConfig)

