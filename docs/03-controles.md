# Check 3 — Desarrollo seguro (con apoyo de IA)

Cada requisito del Check 3 se cumple con un control en el código, enlazado a las líneas exactas (permalink) y respaldado por una prueba automatizada en `tests/test_security.py`.

**Resultado de las pruebas:** 16 de 16 pasan (`pytest --cov=app`), con 86 % de cobertura.

## Requisitos del Check 3 y dónde se cumplen

| # | Requisito del Check 3 | Control implementado | Código (permalink) | Prueba automatizada |
| --- | --- | --- | --- | --- |
| 1 | Contraseñas con Argon2id o bcrypt; nunca en texto plano, MD5 ni SHA-1 | Hash **Argon2id** (argon2-cffi); verificación que no lanza excepciones; contraseña de 12+ caracteres con mayúsculas, minúsculas y números | [app/security.py#L13-L25](https://github.com/alexisd87/SafeMed/blob/faf28aac737fdadf212c8b097855ff02a853828f/app/security.py#L13-L25) · [app/forms.py#L6-L11](https://github.com/alexisd87/SafeMed/blob/4cdfc34d18be5dab4008730ac42dcbcae9435a2b/app/forms.py#L6-L11) | `test_password_stored_with_argon2id` |
| 2a | Cookie de sesión HttpOnly, Secure y SameSite | `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE` (siempre true en Render), `SameSite=Lax`, expiración de 30 min | [app/config.py#L20-L28](https://github.com/alexisd87/SafeMed/blob/f84e3501c4ed87af7372e167f137f563f62ea137/app/config.py#L21-L28) | `test_login_ok_and_session_cookie_flags` |
| 2b | Sesión nueva al iniciar sesión (anti-fijación) | `session.clear()` antes de `login_user` | [app/auth/routes.py#L26-L28](https://github.com/alexisd87/SafeMed/blob/d0e364e15898742bdb739e89a8dd5d3940d3cc29/app/auth/routes.py#L26-L28) | `test_session_cleared_on_login` |
| 2c | Cierre de sesión real | `POST /logout` con CSRF, `logout_user()` y `session.clear()` | [app/auth/routes.py#L59-L67](https://github.com/alexisd87/SafeMed/blob/b7f5e3a4eaf0051bd8df5f2a43b804fb8df6aeb8/app/auth/routes.py#L59-L67) | `test_logout_invalidates_session` |
| 3a | Control de acceso en el servidor **por rol** | Decorador `role_required` en cada ruta (403 y registro `access_denied`) | [app/security.py#L28-L41](https://github.com/alexisd87/SafeMed/blob/4f5155dcaf1a57e002c694f9d5d248d8f285289f/app/security.py#L28-L41) | `test_patient_cannot_access_admin` |
| 3b | Control de acceso **por objeto** (anti-IDOR), paciente | Cada consulta filtra por `patient_id = usuario actual`; si no es suya, 404 | [app/patient/routes.py#L14-L23](https://github.com/alexisd87/SafeMed/blob/7bc8739bd28ef51fc97650c3e0bafe0e39b62d09/app/patient/routes.py#L14-L23) | `test_idor_patient_cannot_see_other_appointment` · `test_idor_patient_cannot_cancel_other_appointment` |
| 3c | Control de acceso por objeto, médico | Cada consulta filtra por `doctor_id = usuario actual` | [app/doctor/routes.py#L12-L20](https://github.com/alexisd87/SafeMed/blob/df5a1a803ac5bab9e9970d06ac362e61b7a50378/app/doctor/routes.py#L12-L20) | `test_doctor_cannot_read_notes_of_other_doctor` |
| 3d | El rol no lo elige el usuario (asignación masiva) | El formulario de registro no tiene campo rol; el servidor asigna `patient` | [app/forms.py#L19-L20](https://github.com/alexisd87/SafeMed/blob/fa73ed74eae7989627af0a729cef379800833d3a/app/forms.py#L19-L20) · [app/auth/routes.py#L48-L49](https://github.com/alexisd87/SafeMed/blob/fa73ed74eae7989627af0a729cef379800833d3a/app/auth/routes.py#L48-L49) | `test_register_ignores_role_field` |
| 4a | Validación de entradas | Flask-WTF valida tipo, formato y longitud de cada campo en el servidor; límite de 1 MB por petición | [app/forms.py](https://github.com/alexisd87/SafeMed/blob/e65d4d2ae5bffaba23efe3105b08afb863df23a6/app/forms.py#L1-L52) · [app/config.py#L30-L31](https://github.com/alexisd87/SafeMed/blob/e65d4d2ae5bffaba23efe3105b08afb863df23a6/app/config.py#L30-L31)| `test_invalid_registration_rejected` |
| 4b | Consultas con ORM (nada de SQL armado con texto) | SQLAlchemy: todas las consultas con `db.select(...).filter_by(...)` | [app/models.py](https://github.com/alexisd87/SafeMed/blob/8f91ccf3aacdc01f0ce6530d2002691f8d69e36b/app/models.py#L1-L59) · [app/patient/routes.py#L30-L34](https://github.com/alexisd87/SafeMed/blob/8a1fdadcacdae19046ae586d31df62f5db0a2416/app/patient/routes.py#L30-L34) | `test_sql_injection_rejected` |
| 4c | Salida escapada contra XSS | Autoescape de Jinja2 + Content Security Policy sin scripts en línea | [app/__init__.py#L9-L16](https://github.com/alexisd87/SafeMed/blob/93844d017549a489c32ecfcad0308e0c7384ad5e/app/__init__.py#L9-L16) | `test_xss_is_escaped_in_notes` |
| 5a | Protección CSRF (se usan cookies) | `CSRFProtect` global + `{{ form.hidden_tag() }}` en cada formulario | [app/__init__.py#L29](https://github.com/alexisd87/SafeMed/blob/a46aca00d92ab20a22d4a3e7b5e94bb8f2a9ebf2/app/__init__.py#L29) | `test_post_without_csrf_is_rejected` |
| 5b | Límite de intentos en el inicio de sesión | Flask-Limiter: 5 intentos por minuto por IP; el 6.º recibe 429 | [app/auth/routes.py#L15](https://github.com/alexisd87/SafeMed/blob/0866210d684df9dae4f2a5d3c453bc06358075d0/app/auth/routes.py#L15) | `test_rate_limit_blocks_sixth_attempt` |
| 5c | Mensaje que no revela si el usuario existe | Mismo mensaje y siempre se verifica un hash (también uno ficticio) | [app/auth/routes.py#L22-L35](https://github.com/alexisd87/SafeMed/blob/46db5d86d74d0cdd9993cfb2144595823522768b/app/auth/routes.py#L22-L35) | `test_generic_error_does_not_reveal_user` |
| 6a | Errores sin detalles internos | Sin modo debug; páginas 400/403/404/429/500 genéricas; el detalle solo va al log | [app/__init__.py#L75-L97](https://github.com/alexisd87/SafeMed/blob/ca6cf7b8784bebdce99b3486daa0c1a3becae693/app/__init__.py#L75-L97) | `test_errors_do_not_leak_details` |
| 6b | Secretos solo en variables de entorno | `SECRET_KEY` y `DATABASE_URL` se leen del entorno; la app no arranca sin `SECRET_KEY`; `.env` en `.gitignore` | [app/config.py#L17](https://github.com/alexisd87/SafeMed/blob/94e0886090e7a7ca165f438d62fb48e126c24eec/app/config.py#L17) · [app/__init__.py#L22-L23](https://github.com/alexisd87/SafeMed/blob/94e0886090e7a7ca165f438d62fb48e126c24eec/app/__init__.py#L22-L23) · [.gitignore](https://github.com/alexisd87/SafeMed/blob/716545336e53490e2829780ef95e8964201e944b/.gitignore#L1-L231) | `test_missing_secret_key_rejected` |
| 7 | USO_DE_IA.md completo (sección C) | Herramientas, tareas, prompts y correcciones | [USO_DE_IA.md](https://github.com/alexisd87/SafeMed/blob/7f8be4638fa022a738eaec3bb2e44bc4f15ceec3/USO_DE_IA.md?plain=1#L1-L32) | — |

## Controles adicionales

| Control | Amenaza (Check 1) | Código |
| --- | --- | --- |
| Cabeceras de seguridad (HSTS, CSP, X-Frame-Options DENY) y HTTPS obligatorio | I2, S2 | [app/__init__.py#L35-L43](https://github.com/alexisd87/SafeMed/blob/975bd40c8ee6c6bfd9656347aa12ce5345d21888/app/__init__.py#L35-L44) |
| Bitácora de auditoría (no repudio) | R1 | [app/models.py#L52-L59](https://github.com/alexisd87/SafeMed/blob/2806f528e64d7b8a00c0abe8bc58e3032300b550/app/models.py#L52-L59) · [app/security.py#L44-L47](https://github.com/alexisd87/SafeMed/blob/2806f528e64d7b8a00c0abe8bc58e3032300b550/app/security.py#L44-L47) |
| Registro de eventos de seguridad sin datos sensibles | — | [app/logging_conf.py](https://github.com/alexisd87/SafeMed/blob/02461a598e5d58f218c7505254ebad0e6b87e7f0/app/logging_conf.py#L1-L36) |

## Cómo reproducir las pruebas

```bash
pip install -r requirements-dev.txt
pytest --cov=app
```
