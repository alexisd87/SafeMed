# Informe final — SafeMed

**Asignatura:** Aplicaciones Seguras (postgrado) — Universidad Tecnológica de Panamá
**Facilitador:** Prof. Juan Antonio Zamora Arosemena
**Equipo:** [Safemed] — [Kathyusca Guerra], [María Fernanda Díaz], [Anibal González], [Alexis Pérez]
**Repositorio:** https://github.com/alexisd87/SafeMed — **URL:** https://safemed-v7wl.onrender.com/

## 1. Resumen de la aplicación

SafeMed es una aplicación web diseñada para gestionar citas médicas y notas clínicas de un centro médico ficticio. Cuenta con tres roles de usuario: paciente, médico y administrador. Está desarrollada en Python 3.12 y Flask, utilizando SQLite como base de datos. Incorpora controles de autenticación, autorización y protección de la información, además de un pipeline DevSecOps que automatiza las pruebas, el análisis de seguridad, el escaneo de vulnerabilidades y el despliegue en Render. Todos los datos utilizados son ficticios.

## 2. Decisiones de seguridad más importantes

| # | Decisión | Amenaza que mitiga | Evidencia |
| --- | --- | --- | --- |
| 1 | Autorización por objeto en cada consulta (filtro por propietario, 404 si no es suyo) | IDOR (I1, H5) | 3 pruebas automatizadas |
| 2 | Argon2id + límite de 5 intentos/min + mensaje genérico + hash ficticio | Fuerza bruta y enumeración (S1, I4) | Incidente simulado: bloqueo en el 6.º intento |
| 3 | Secretos solo en variables de entorno; la app no arranca sin SECRET_KEY; Gitleaks en el pipeline | Secretos publicados (I3, H1) | Gitleaks en verde |
| 4 | Pipeline con controles de seguridad y aprobación previa al despliegue: Quality Gate, pip-audit, Trivy, ruleset, CODEOWNERS y aprobación en production | Código no revisado o vulnerable en producción (R2, E3) | Ejecución en verde con publicar aprobado |
| 5 | Despliegue por digest de la imagen escaneada, contenedor sin root | Imagen alterada (T3) | Paso de despliegue del pipeline |

## 3. Riesgos que quedan abiertos

| Riesgo | Por qué sigue abierto | Cómo se atendería |
| --- | --- | --- |
| Sin segundo factor de autenticación | No se incluyó en el alcance inicial del proyecto | Implementar TOTP para médicos y administradores |
| Limitador de intentos en memoria | Se reinicia con cada despliegue y no se comparte entre instancias | Redis gestionado como almacén de Flask-Limiter |
| Bloqueo solo por IP | Un ataque distribuido desde muchas IP no se frena | Bloqueo progresivo por cuenta |
| Sin respaldos verificados de la BD | SQLite se encuentra en almacenamiento temporal de Render | Implementar almacenamiento persistente, respaldos y pruebas de restauración |
| Retención corta de logs | No se cuenta con una estrategia de conservación de registros a largo plazo | Centralizar los logs en un SIEM y configurar alertas |
| Notas clínicas sin cifrado a nivel de campo | El contenido se almacena directamente sin cifrado a nivel de aplicación | Cifrado de campos con claves administradas mediante un gestor de secretos |

## 4. Lecciones aprendidas del uso de IA

- La IA aceleró el esqueleto, las pruebas y el pipeline, pero **todos** sus errores fueron de configuración y de contexto: dominios de correo inválidos para el validador, un paquete faltante, un limitador que no funcionaba con varios workers y SHAs de etiquetas en vez de commits.
- Pedir la seguridad de forma explícita en el prompt funcionó mejor que pedirla después.
- Las pruebas automatizadas fueron la forma más rápida de verificar que lo generado hacía lo que decía.
- Ningún paquete se instaló sin verificarlo en PyPI, y nunca se pegaron secretos en el chat.

## 5. Aporte de cada integrante

| CHECKs | Nombre | Aporte de cada participante | 
| --- | --- | --- | 
| Check 1 | Propuesta y modelo de amenazas | Todos participamos | 
| Check 2 | Análisis de vulnerabilidades  | Todos participamos | 
| Check 3 | Desarrollo seguro (con apoyo de IA) | Anibal, Maria, y Kathyusca |
| Check 4 | Análisis estático (SAST) | Alexis |
| Check 5 | Pipeline CI/CD seguro | Maria y Kathyusca|
| Check 6 | Despliegue seguro en la nube | Maria y Kathyusca |
| Check 7 |  Monitoreo y respuesta a incidentes | Maria y Kathyusca|
| Check 8 | Informe final y defensa | Maria y Kathyusca |
