# Uso de inteligencia artificial

> Equipo SafeMed: alexisd87, aogreid1687, kathyusca-appseg y mafer007. Cada integrante revisa que su fila diga lo que realmente hizo; el profesor evalúa que sea honesto y específico.

## Herramientas usadas

| Herramienta | Versión o plan |
| --- | --- | 
| Claude | Pro |
| ChatGPT | Pro |
| Claude | Gratis | 
| Geminis | Gratis |

## Para qué tareas

| Tarea | Herramienta | Qué produjo | Cómo se verificó |
| --- | --- | --- | --- |
| Borrador del modelo de amenazas y matriz STRIDE | Claude | Lista inicial de amenazas | Revisada y ajustada por el equipo contra el DFD |
| Esqueleto de la app Flask y controles de seguridad | Claude | Código base de rutas, formularios y configuración | Lectura línea por línea en el Codespace y 16 pruebas pytest en verde |
| Pruebas automatizadas | Claude | tests/test_security.py | Ejecución en el Codespace (16 passed) y prueba de control: al quitar el filtro por propietario, la prueba de IDOR falla |

## Prompts representativos

1. «Implementa el inicio de sesión en Flask con contraseñas en Argon2id usando argon2-cffi, cookie de sesión HttpOnly, Secure y SameSite=Lax, límite de 5 intentos por minuto con Flask-Limiter y mensajes de error que no revelen si el usuario existe.»
2. «Escribe una ruta Flask que muestre una cita médica solo si pertenece al usuario autenticado; si no, responde 404. Usa SQLAlchemy 2.x, sin SQL armado con texto, y agrega una prueba pytest que intente el IDOR cambiando el id.»

## Reglas que seguimos

- Nunca pegamos secretos, tokens, archivos .env ni datos personales en un agente.
- Cada paquete sugerido se verificó en pypi.org (existe, es el oficial y está mantenido).
- El código generado pasó por las mismas pruebas, SonarQube, pipeline y revisión de PR que el resto.
- Cualquier integrante puede explicar cualquier parte del código.
