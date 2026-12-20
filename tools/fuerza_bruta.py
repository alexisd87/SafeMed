"""Simulación de incidente (Check 7): fuerza bruta contra el login.
USAR SOLO CONTRA LA URL DEL PROPIO EQUIPO.
Uso: python tools/fuerza_bruta.py https://<su-app>.onrender.com paciente1@safemed.example.com
"""
import re
import sys
import time
from datetime import datetime

import requests

base, email = sys.argv[1].rstrip("/"), sys.argv[2]
s = requests.Session()
for i in range(1, 11):
    page = s.get(f"{base}/login", timeout=60).text
    token = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', page).group(1)
    r = s.post(f"{base}/login", timeout=60,
               data={"email": email, "password": f"ClaveFalsa{i:03d}", "csrf_token": token})
    estado = "BLOQUEADO (429)" if r.status_code == 429 else r.status_code
    print(f"{datetime.now():%H:%M:%S} intento {i:2d} -> {estado}")
    time.sleep(0.5)
