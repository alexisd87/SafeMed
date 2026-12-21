# Check 7 — Monitoreo y respuesta a incidentes

## 7.1 Monitoreo implementado

| Componente | Qué hace | Archivo |
| --- | --- | --- |
| /health | Comprueba que la app y la base de datos responden; no expone versiones | app/main/routes.py |
| Cabeceras de seguridad | HSTS, CSP, X-Frame-Options DENY, X-Content-Type-Options, Referrer-Policy, Cache-Control no-store | app/__init__.py |
| Registro de eventos | JSON por stdout con login_ok, login_fail, rate_limited, access_denied, logout, register y role_assigned; sin contraseñas, tokens ni datos clínicos | app/logging_conf.py |
| Workflow Monitoreo | Cada 30 minutos verifica /health, las 4 cabeceras clave y la redirección HTTP→HTTPS | .github/workflows/monitoreo.yml |
| Alertas por correo | GitHub envía un correo a los integrantes cuando el workflow falla | Configuración de notificaciones de GitHub |

**Ejecución en verde del workflow Monitoreo:** [enlace]

## 7.2 Informe del incidente simulado: fuerza bruta al inicio de sesión

**Tipo:** intento de adivinación de contraseña (fuerza bruta) contra una cuenta ficticia.
**Objetivo:** paciente1@safemed.example.com, en la URL del propio equipo.
**Herramienta:** `tools/fuerza_bruta.py` (10 contraseñas erróneas con token CSRF válido).
**Impacto:** ninguno. No se comprometió ninguna cuenta.

### Línea de tiempo

> Ensayo hecho en local el 17/12/2026 (hora de Panamá). Repitan la simulación contra Render y reemplacen horas, IP y captura.

| Hora | Evento |
| --- | --- |
| 21:14:08 | Primer intento fallido; queda registrado `login_fail` |
| 21:14:08–21:14:11 | Intentos 1 a 5: respuesta 200 con "Credenciales inválidas"; 5 eventos `login_fail` desde la misma IP |
| 21:14:11 | Intento 6: respuesta **429**; evento `rate_limited` en /login |
| 21:14:11–21:14:13 | Intentos 7 a 10: todos 429; el ataque queda contenido |
| +1 min | La ventana del limitador se libera automáticamente |

### Detección

Cinco `login_fail` seguidos desde la misma IP en menos de un minuto, seguidos de `rate_limited`, son la firma del ataque. En producción se ven en *Logs* de Render filtrando por `login_fail` o `rate_limited`.

### Contención

El límite de 5 intentos por minuto por IP (Flask-Limiter) bloqueó automáticamente desde el sexto intento con HTTP 429. La contraseña nunca fue adivinada y, al verificarse con Argon2id, cada intento cuesta tiempo de cómputo al atacante.

### Evidencia en los logs

```text
{"ts": "2026-12-18T02:14:08+00:00", "level": "WARNING", "event": "login_fail", "ip": "127.0.0.1"}
{"ts": "2026-12-18T02:14:09+00:00", "level": "WARNING", "event": "login_fail", "ip": "127.0.0.1"}
{"ts": "2026-12-18T02:14:09+00:00", "level": "WARNING", "event": "login_fail", "ip": "127.0.0.1"}
{"ts": "2026-12-18T02:14:10+00:00", "level": "WARNING", "event": "login_fail", "ip": "127.0.0.1"}
{"ts": "2026-12-18T02:14:11+00:00", "level": "WARNING", "event": "login_fail", "ip": "127.0.0.1"}
{"ts": "2026-12-18T02:14:11+00:00", "level": "WARNING", "event": "rate_limited", "ip": "127.0.0.1", "path": "/login"}
{"ts": "2026-12-18T02:14:12+00:00", "level": "WARNING", "event": "rate_limited", "ip": "127.0.0.1", "path": "/login"}
```

Salida del script:

```text
21:14:08 intento  1 -> 200
21:14:09 intento  2 -> 200
21:14:09 intento  3 -> 200
21:14:10 intento  4 -> 200
21:14:11 intento  5 -> 200
21:14:11 intento  6 -> BLOQUEADO (429)
21:14:12 intento  7 -> BLOQUEADO (429)
21:14:12 intento  8 -> BLOQUEADO (429)
21:14:13 intento  9 -> BLOQUEADO (429)
21:14:13 intento 10 -> BLOQUEADO (429)
```

Captura de los logs de Render: `docs/evidencias/logs-incidente.png`

Los logs no contienen el correo atacado ni las contraseñas probadas: solo evento, hora e IP.

### Qué se mejoraría

1. **Bloqueo por cuenta además de por IP**, con espera progresiva, para frenar ataques distribuidos desde muchas IP.
2. **Alerta automática** cuando haya más de N `login_fail` en 5 minutos (por ejemplo, con un drain de logs de Render hacia un SIEM o un servicio de alertas).
3. **Almacén compartido (Redis)** para el limitador, para que el conteo sobreviva a reinicios y escale a varias instancias.
4. **Segundo factor (TOTP)** para médicos y administradores.
5. **Retención de logs** más larga que la del plan gratuito.
