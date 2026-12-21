# Check 7 — Monitoreo y respuesta a incidentes

## Incidente simulado
Intento de fuerza bruta contra el inicio de sesión de SafeMed, utilizando credenciales ficticias.

## Fecha
20 de diciembre de 2026, Hora: 10:53 p.m.

## Línea de tiempo
- Se realizaron intentos consecutivos de inicio de sesión con credenciales incorrectas.
- Se observaron eventos de autenticación fallida.
- La aplicación devolvió el código HTTP 429.

## Detección
Mediante los registros de seguridad de Render y las herramientas de desarrollo de Chrome.

## Contención
El mecanismo de rate limiting restringió las solicitudes excesivas de autenticación.

## Evidencias
- Captura del registro de eventos login_fail.
- Captura del código HTTP 429 en Chrome.

## Mejoras propuestas
- Mejorar la trazabilidad de los bloqueos HTTP 429 mediante registros específicos de seguridad.

- Incorporar pruebas automatizadas que verifiquen que los logs no exponen información sensible.

- Definir un protocolo de respuesta a incidentes con responsables, tiempos de atención y procedimientos de recuperación.

  ## Captura de Log

  ### -Bloqueo de solicitudes excesivas

<img width="1600" height="915" alt="WhatsApp Image 2026-12-20 at 22 48 24" src="https://github.com/user-attachments/assets/e2e57972-f425-4569-bda9-acade78a4098" />


 ### -login fallido
<img width="1600" height="907" alt="WhatsApp Image 2026-12-20 at 221 48 24" src="https://github.com/user-attachments/assets/8f039355-e0b5-47b9-bda6-3c7337d4be81" />
