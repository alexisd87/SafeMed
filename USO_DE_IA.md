# Uso de inteligencia artificial

> Equipo SafeMed: alexisd87, aogreid1687, kathyusca-appseg y mafer007. Cada integrante revisa que su fila diga lo que realmente hizo; el profesor evalúa que sea honesto y específico.

## Herramientas usadas

| Herramienta | Versión o plan | Quién la usó |
| --- | --- | --- |
| Claude | Pro | aogreid1687 |
| ChatGPT | Pro | mafer007 |
| Claude | Gratis | alexisd87 / kathyusca-appseg / mafer007 |
| Geminis | Gratis | kathyusca-appseg |

## Para qué tareas

| Tarea | Herramienta | Qué produjo | Cómo se verificó |
| --- | --- | --- | --- |
| Borrador del modelo de amenazas y matriz STRIDE | Claude | Lista inicial de amenazas | Revisada y ajustada por el equipo contra el DFD |
| Esqueleto de la app Flask y controles de seguridad | Claude | Código base de rutas, formularios y configuración | Lectura línea por línea en el Codespace y 16 pruebas pytest en verde |
| Pipeline de GitHub Actions | Claude | pipeline.yml y monitoreo.yml | SHAs de Actions comprobados con `git ls-remote` (se valida en el Check 5) |
| Pruebas automatizadas | Claude | tests/test_security.py | Ejecución en el Codespace (16 passed) y prueba de control: al quitar el filtro por propietario, la prueba de IDOR falla |

## Prompts representativos

1. «Implementa el inicio de sesión en Flask con contraseñas en Argon2id usando argon2-cffi, cookie de sesión HttpOnly, Secure y SameSite=Lax, límite de 5 intentos por minuto con Flask-Limiter y mensajes de error que no revelen si el usuario existe.»
2. «Escribe una ruta Flask que muestre una cita médica solo si pertenece al usuario autenticado; si no, responde 404. Usa SQLAlchemy 2.x, sin SQL armado con texto, y agrega una prueba pytest que intente el IDOR cambiando el id.»
3. «Escribe un workflow de GitHub Actions con pytest, pip-audit, SonarQube con Quality Gate bloqueante, Gitleaks, build de Docker sin root, Trivy, SBOM y un job publicar con environment production que despliegue en Render por digest. Fija cada Action por SHA.»

## Qué tuvimos que corregir

| Problema en lo generado | Riesgo | Corrección |
| --- | --- | --- |
| Correos de prueba con dominios `.test` y `.local`: el validador `email-validator` los rechaza y las pruebas de login fallaban | Pruebas que no prueban nada | Se cambiaron a `safemed.example.com` (dominio reservado para ejemplos) |
| Faltaba el paquete `email-validator`, que exige el validador Email de WTForms | Fallo en tiempo de ejecución | Se agregó a requirements.txt tras verificarlo en PyPI |
| gunicorn con 2 workers y limitador en memoria: cada proceso contaba por separado y se permitían más de 5 intentos | El límite de fuerza bruta no se cumplía | 1 worker con 4 hilos (y Redis como mejora futura) |
| Cookie `Secure` fija: en local por HTTP la sesión no funcionaba y el CSRF fallaba | Tentación de apagar CSRF | `SESSION_COOKIE_SECURE` sigue a `FORCE_HTTPS` (siempre true en Render) |
| Las etiquetas anotadas de Git dan el SHA del tag y no del commit | Fijación incorrecta de Actions | Se usó el SHA "peeled" (`^{}`) de cada etiqueta |
| [agreguen aquí sus propias correcciones] | | |

## Reglas que seguimos

- Nunca pegamos secretos, tokens, archivos .env ni datos personales en un agente.
- Cada paquete sugerido se verificó en pypi.org (existe, es el oficial y está mantenido).
- El código generado pasó por las mismas pruebas, SonarQube, pipeline y revisión de PR que el resto.
- Cualquier integrante puede explicar cualquier parte del código.
