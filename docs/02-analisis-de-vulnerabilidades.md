# Check 2 — Análisis de vulnerabilidades
Revisión contra el **OWASP Top 10:2025**, la edición vigente, y hallazgos con CWE y CVSS v3.1.

## Revisión por categoría OWASP Top 10:2025

| Categoría | ¿Aplica? | Cómo podría explotarse en SafeMed | Control que lo previene |
| --- | --- | --- | --- |
| A01 Broken Access Control | Sí | IDOR en /citas/<id> o /medico/citas/<id>; un paciente entra a /admin | Filtro por propietario en cada consulta y role_required; denegar por defecto |
| A02 Security Misconfiguration | Sí | Modo debug activo, cabeceras ausentes, cookies sin Secure | Sin debug en gunicorn; Talisman (CSP, HSTS, X-Frame-Options); configuración por entorno |
| A03 Software Supply Chain Failures | Sí | Paquete vulnerable o inventado por la IA (slopsquatting); Action comprometida | Versiones fijadas, pip-audit, Dependabot, Trivy, SBOM, Actions por SHA |
| A04 Cryptographic Failures | Sí | Contraseñas con hash débil; tráfico sin TLS | Argon2id; HTTPS obligatorio con HSTS de 1 año |
| A05 Injection | Sí | SQLi en parámetros; XSS almacenado en notas clínicas | ORM; autoescape de Jinja2; CSP sin scripts en línea |
| A06 Insecure Design | Sí | Registro que permite elegir rol; ausencia de límites de negocio | Modelo de amenazas previo; rol asignado en el servidor; fechas futuras obligatorias |
| A07 Authentication Failures | Sí | Fuerza bruta; enumeración de usuarios; sesión fija | Límite de intentos, mensaje genérico, contraseña de 12+ caracteres, nueva sesión al entrar |
| A08 Software or Data Integrity Failures | Sí | Imagen alterada antes del despliegue | Pipeline con aprobación en production; despliegue por digest |
| A09 Security Logging & Alerting Failures | Sí | Un ataque pasa sin registro ni aviso | Logs JSON de seguridad; workflow Monitoreo con alertas por correo |
| A10 Mishandling of Exceptional Conditions | Sí | Excepción que filtra trazas o deja pasar una petición (falla abierta) | Manejadores de errores genéricos; ante duda, 403/404 |

## Hallazgos con CWE y CVSS

Los hallazgos describen lo que pasaría **sin** el control correspondiente. Fueron el insumo para priorizar el desarrollo.

| # | Hallazgo | OWASP | CWE | Vector CVSS 3.1 | Puntaje | Prioridad |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | SECRET_KEY escrita en el código | A02 | CWE-798 | AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H | 9.8 Crítica | 1 |
| H2 | SQL concatenado en una búsqueda | A05 | CWE-89 | AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H | 8.8 Alta | 2 |
| H3 | Paciente que escala a administrador | A01 | CWE-285 | AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H | 8.8 Alta | 3 |
| H4 | Login sin límite de intentos | A07 | CWE-307 | AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N | 7.4 Alta | 4 |
| H5 | IDOR en /citas/<id> | A01 | CWE-639 | AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N | 6.5 Media | 5 |
| H6 | CSRF al cancelar citas | A01 | CWE-352 | AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:H/A:N | 6.5 Media | 6 |
| H7 | XSS almacenado en notas clínicas | A05 | CWE-79 | AV:N/AC:L/PR:L/UI:R/S:C/C:L/I:L/A:N | 5.4 Media | 7 |
| H8 | Errores con trazas internas | A10 | CWE-209 | AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N | 5.3 Media | 8 |

Vectores verificables en la calculadora oficial: https://www.first.org/cvss/calculator/3.1

## Priorización

1. **H1 primero:** es crítico, no requiere autenticación y compromete todas las sesiones. Además, una vez publicado en Git no se puede "borrar": hay que rotarlo.
2. **H2 y H3:** con una cuenta de paciente, que cualquiera puede crear, dan control total de los datos.
3. **H4:** habilita tomar cuentas reales; se combina con contraseñas débiles.
4. **H5 y H6:** exponen o alteran datos de una persona a la vez. H5 baja en puntaje pero es el ataque más probable en una app de citas, por eso tiene pruebas automatizadas dedicadas.
5. **H7 y H8:** impacto acotado gracias al autoescape de Jinja2 y a la CSP, pero se verifican igual con pruebas.
