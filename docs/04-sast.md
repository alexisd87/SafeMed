# Check 4 — Análisis estático (SAST) con SonarQube Cloud

**Proyecto:** https://sonarcloud.io/project/overview?id=alexisd87_SafeMed

**Quality Gate:** SonarCloud, en verde. Captura: 
<img width="1908" height="925" alt="Captura de pantalla 2026-12-19 222245" src="https://github.com/user-attachments/assets/4c4d0de5-a88b-4e17-b89a-c57fb11824a3" />

## Configuración

- Análisis desde el pipeline (Automatic Analysis desactivado) con sonar-analysis.yml : si el Quality Gate falla, el job `calidad` falla y el ruleset impide fusionar el PR.
- Cobertura enviada desde pytest (`coverage.xml`).
- Token `SONAR_TOKEN` guardado solo como secreto de GitHub Actions.

## Hallazgos corregidos (antes y después)

### 1. Define a constant instead of duplicating this literal "'self'" 4 times.
Archivo: app/_init_.py
Línea: 10
Severidad: High
<img width="962" height="818" alt="Captura de pantalla 2026-12-19 212709" src="https://github.com/user-attachments/assets/075c642e-8788-48c0-be50-432df90f1346" />

  ## Antes y Después
<img width="1865" height="917" alt="Captura de pantalla 2026-12-19 214548" src="https://github.com/user-attachments/assets/01ca68f3-9e10-48ae-abe2-1be7621c8a5b" />

### 2. Fix the syntax of this issue suppression comment.
Archivo: app/config.py
Línea: 46
Severidad: Medium
<img width="963" height="823" alt="Captura de pantalla 2026-12-19 212742" src="https://github.com/user-attachments/assets/91f11397-48b2-44af-85c1-6a68134f2cd1" />

  ## Antes y Después
<img width="1882" height="691" alt="Captura de pantalla 2026-12-19 220537" src="https://github.com/user-attachments/assets/9007790e-4192-47f0-8a88-9cf40c93c205" />

### 3. Split this composite assertion into separate assertions.
Archivo: tests/test_security.py
Línea: 18
Severidad: Medium
<img width="960" height="827" alt="Captura de pantalla 2026-12-19 212806" src="https://github.com/user-attachments/assets/f160d952-4a76-4df9-a162-d680ac0b3bb1" />

  ## Antes y Después
<img width="1877" height="722" alt="Captura de pantalla 2026-12-19 221557" src="https://github.com/user-attachments/assets/71aa2160-c296-470b-a569-c686c2ad9b6b" />
