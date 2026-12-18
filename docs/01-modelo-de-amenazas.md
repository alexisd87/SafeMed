# Check 1 - Propuesta y modelo de amenazas

##1. Descripción de la aplicación

**Nombre de la aplicación:** SafeMed

SafeMed es una aplicación web diseñada para gestionar citas médicas de manera segura, permitiendo a los pacientes solicitar, consultar y cancelar sus citas, mientras que los administradores gestionan las solicitudes. El sistema incorpora controles de autenticación, autorización y protección de la información para garantizar la confidencialidad, integridad y disponibilidad de los datos.

<img width="2134" height="850" alt="diagrama-elementos" src="https://github.com/user-attachments/assets/533c57f1-4dc9-4634-85cc-973afd652464" />

### Ficha de la aplicación

| Elemento | Descripción |
| --- | --- |
| Nombre del sistema | SafeMed, aplicación web de citas médicas |
| Funcionalidad principal | Agendar citas y registrar notas clínicas de un centro médico ficticio |
| Componentes | Frontend web (plantillas Jinja2), backend Flask organizado en módulos (autenticación, pacientes, médicos, administración), base de datos PostgreSQL, pipeline CI/CD, monitoreo |
| Tecnologías | Python 3.12, Flask 3, SQLAlchemy, Argon2id, Docker, GitHub Actions, SonarQube Cloud, GHCR, Render |
| Alcance inicial | Registro e inicio de sesión, gestión de citas por el paciente, agenda y notas del médico, gestión de personal y bitácora de auditoría del administrador |

### Tipos de usuarios

SafeMed está dirigido a tres tipos de usuarios, diferenciados según sus funciones y responsabilidades dentro del sistema:

- **Paciente:** Persona que utiliza la plataforma para solicitar, consultar y cancelar sus propias citas médicas.

- **Médico:** Profesional de la salud encargado de consultar su agenda de citas y registrar las notas clínicas correspondientes a sus consultas.

- **Administrador:** Personal responsable de gestionar las cuentas de usuarios, administrar el acceso al sistema y supervisar la bitácora de auditoría.

### Roles

| Rol | Puede | No puede |
| --- | --- | --- |
| Paciente | Registrarse, crear, ver y cancelar sus propias citas | Ver citas o notas de otros pacientes; entrar a /medico o /admin |
| Médico | Ver su agenda y escribir notas clínicas de sus citas | Ver citas de otros médicos; administrar usuarios |
| Administrador | Crear médicos y administradores, activar o desactivar cuentas, ver la bitácora de auditoría | Leer notas clínicas |

**Datos que maneja:** cuentas (nombre, correo, hash Argon2id de la contraseña, rol), citas (fecha, médico, motivo, estado), notas clínicas y bitácora de auditoría (usuario, acción, objetivo, IP, fecha).

**Arquitectura:** Python 3.12 + Flask 3, Flask-SQLAlchemy (ORM) sobre PostgreSQL en Render, Flask-Login (sesión), Flask-WTF (CSRF y validación), Flask-Limiter (límite de intentos), Flask-Talisman (HTTPS y cabeceras), gunicorn en un contenedor sin root publicado en GHCR y desplegado en Render por el pipeline de GitHub Actions.


