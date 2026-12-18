# Check 1 - Propuesta y modelo de amenazas

##1. Descripción de la aplicación

**Nombre de la aplicación:** SafeMed

SafeMed es una aplicación web diseñada para gestionar citas médicas de manera segura, permitiendo a los pacientes solicitar, consultar y cancelar sus citas, mientras que los administradores gestionan las solicitudes. El sistema incorpora controles de autenticación, autorización y protección de la información para garantizar la confidencialidad, integridad y disponibilidad de los datos.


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

## Activos y criticidad

| Activo | Tipo | Criticidad | Por qué |
| --- | --- | --- | --- |
| Notas clínicas | Datos | Alta | Información de salud: su fuga o alteración tiene el mayor impacto |
| Hashes de contraseñas | Credenciales | Alta | Su robo permite ataques offline contra las cuentas |
| SECRET_KEY de Flask | Secreto | Alta | Permite falsificar cookies de sesión de cualquier usuario |
| DATABASE_URL | Secreto | Alta | Acceso directo a todos los datos |
| Base de datos PostgreSQL | Componente | Alta | Almacena todos los datos |
| Token de deploy de Render y SONAR_TOKEN | Secretos de CI | Alta | Permiten desplegar código o alterar el análisis |
| Citas | Datos | Media | Revelan con qué médico y por qué consulta una persona |
| Cookie de sesión | Credencial temporal | Media | Su robo permite suplantar al usuario por 30 minutos |
| Bitácora de auditoría y logs | Datos | Media | Evidencia para investigar incidentes y evitar repudio |
| Imagen del contenedor en GHCR | Componente | Media | Si se altera, se ejecuta código no revisado |
| Cuentas de GitHub del equipo | Identidades | Alta | Controlan el código y el pipeline |


**Arquitectura:** Python 3.12 + Flask 3, Flask-SQLAlchemy (ORM) sobre PostgreSQL en Render, Flask-Login (sesión), Flask-WTF (CSRF y validación), Flask-Limiter (límite de intentos), Flask-Talisman (HTTPS y cabeceras), gunicorn en un contenedor sin root publicado en GHCR y desplegado en Render por el pipeline de GitHub Actions.

## Diagrama de Flujo de Datos DFD
<img width="2134" height="850" alt="diagrama-elementos" src="https://github.com/user-attachments/assets/533c57f1-4dc9-4634-85cc-973afd652464" />

## Matriz STRIDE

| ID | Categoría | Amenaza | Posible escenario | Impacto | Probabilidad | Mitigación (implementada en) |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | Spoofing | Fuerza bruta o credential stuffing en /login | Un atacante prueba miles de contraseñas contra la cuenta de un médico | Alto: acceso a notas clínicas | Alta | Argon2id + 5 intentos/min por IP (security.py, auth/routes.py) |
| S2 | Spoofing | Robo o fijación de la cookie de sesión | La cookie se intercepta o se fija antes del login y se reutiliza | Alto: suplantación por 30 min | Media | HttpOnly, Secure, SameSite=Lax; sesión nueva al entrar; expira a los 30 min (config.py) |
| T1 | Tampering | Inyección SQL | Un parámetro manipulado altera la consulta de citas | Crítico: lectura o borrado de la BD | Media | ORM SQLAlchemy, sin SQL concatenado (todas las rutas) |
| T2 | Tampering | CSRF | Una página maliciosa envía un POST que cancela la cita de la víctima | Medio: alteración de datos | Media | Token CSRF de Flask-WTF en todo POST (__init__.py, forms.py) |
| T3 | Tampering | Imagen alterada antes del despliegue | Se publica en el registro una imagen distinta a la escaneada | Crítico: código no revisado en producción | Baja | Despliegue por digest, Trivy, Actions fijadas por SHA (pipeline.yml) |
| R1 | Repudiation | Un médico niega haber escrito o cambiado una nota | Disputa sobre quién registró un diagnóstico | Medio: pérdida de trazabilidad | Media | Bitácora AuditLog con usuario, acción, IP y fecha (models.py, security.py) |
| R2 | Repudiation | Cambio en main sin revisión | Un integrante sube código directo a producción | Alto: cambios sin responsable | Media | Ruleset + PR aprobado por otro + CODEOWNERS (GitHub) |
| I1 | Information disclosure | IDOR | Un paciente cambia /citas/1 por /citas/2 y ve la cita de otro | Alto: fuga de datos de salud | Alta | Consulta filtrada por propietario; 404 si no es suya (patient/routes.py) |
| I2 | Information disclosure | Trazas de error | Una excepción muestra rutas, versiones o SQL | Medio: facilita otros ataques | Media | Sin debug; páginas de error genéricas (__init__.py) |
| I3 | Information disclosure | Secreto publicado en Git | La SECRET_KEY o un token queda en un commit | Crítico: falsificar cualquier sesión | Media | .env ignorado, Gitleaks, secretos en Render (.gitignore, pipeline.yml) |
| I4 | Information disclosure | Enumeración de usuarios | Mensajes o tiempos distintos revelan qué correos existen | Bajo: facilita S1 | Alta | Mensaje único y hash ficticio (auth/routes.py) |
| D1 | Denial of service | Inundación del login | Un script envía cientos de peticiones por minuto | Medio: indisponibilidad | Media | Flask-Limiter: 5/min en login y 200/h global (auth/routes.py, config.py) |
| D2 | Denial of service | Cargas enormes | Formularios con megabytes de texto | Bajo: consumo de recursos | Baja | MAX_CONTENT_LENGTH de 1 MB y longitudes máximas (config.py, forms.py) |
| E1 | Elevation of privilege | Acceso a funciones de otro rol | Un paciente abre /admin/usuarios | Crítico: control de cuentas | Media | Decorador role_required en el servidor (security.py) |
| E2 | Elevation of privilege | Asignación masiva del rol | Se agrega role=admin al formulario de registro | Crítico: cuenta de administrador | Media | El servidor asigna "patient"; el formulario no tiene rol (forms.py, auth/routes.py) |
| E3 | Elevation of privilege | Dependencia vulnerable | Una librería con CVE permite ejecutar código | Crítico: control del servidor | Media | pip-audit, Dependabot, Trivy, versiones fijadas (pipeline.yml) |

Cada categoría STRIDE tiene al menos dos amenazas, 16 en total. Las mitigaciones de esta tabla son la lista de tareas que se implementó en el Check 3.
