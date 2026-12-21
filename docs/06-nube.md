# Check 6 — Despliegue seguro en la nube (Render)

**URL pública:** (https://safemed-v7wl.onrender.com)

**Ejecución del pipeline que desplegó:** (https://github.com/alexisd87/SafeMed/actions/runs/50703439599)

## Cómo se despliega

1. El job `publicar` del pipeline solo corre en `main`, después de que pasan `calidad`, `secretos` e `imagen`.
2. Pide aprobación en el entorno `production` a un integrante distinto del autor.
3. Publica la imagen en GHCR y llama al deploy hook de Render con `imgURL=ghcr.io/…@sha256:<digest>`. Render ejecuta exactamente la imagen escaneada por Trivy, no un build propio.
4. *Auto-Deploy* está desactivado en Render: nadie puede desplegar sin pasar por el pipeline.

## Configuración segura

| Configuración | Valor | Dónde |
| --- | --- | --- |
| Solo HTTPS | Render da TLS en onrender.com; la app redirige HTTP→HTTPS y envía HSTS de 1 año | Render + Talisman |
| Modo debug | Apagado: gunicorn sin `--reload` | Dockerfile |
| Modo debug | sin `FLASK_DEBUG` en Render | Variable de entorno de Render |
| SECRET_KEY | 64 caracteres hexadecimales aleatorios | Variable de entorno de Render |
| DATABASE_URL | URL interna de sqlite de Render | Variable de entorno de Render |
| FORCE_HTTPS | true | Variable de entorno de Render |
| Token del deploy hook | Solo en el secreto RENDER_DEPLOY_HOOK de GitHub | GitHub Secrets |
| Usuario del contenedor | appuser (uid 10001), no root | Dockerfile |

## Matriz de responsabilidad compartida

| Capa | Lo asegura Render | Lo asegura el equipo |
| --- | --- | --- |
| Infraestructura física y centro de datos | Sí: seguridad física, energía, hardware | — |
| Red | Red del proveedor, aislamiento entre clientes, protección básica contra DDoS | Exponer solo el puerto de la app; ningún servicio extra |
| Sistema operativo del host | Parches del host y del entorno de ejecución de contenedores | — |
| TLS | Certificado y terminación HTTPS en onrender.com | Forzar HTTPS, HSTS, cookies Secure |
| Imagen del contenedor | Ejecutarla de forma aislada | Imagen base slim actualizada, usuario sin root, escaneo Trivy, SBOM, despliegue por etiqueta SHA del commit |
| Código de la aplicación | — | Controles OWASP, pruebas, SonarQube, revisión por PR |
| Datos | Infraestructura de almacenamiento temporal | Gestion de Sqlite, control de acceso por rol y objeto, respaldo y protección de los datos |
| Identidades | Autenticación al panel de Render | 2FA en GitHub y Render, mínimo privilegio, roles de la app y contraseñas Argon2id |
| Secretos | Almacenar las variables de entorno | Generarlos, no subirlos a Git, rotarlos si se exponen |
| Monitoreo | Logs de la plataforma | Eventos de seguridad, workflow Monitoreo y respuesta a incidentes |
