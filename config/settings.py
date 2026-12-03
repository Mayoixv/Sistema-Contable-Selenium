"""Configuración de la suite, leída de variables de entorno (o de un .env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")


def _bool(nombre: str, defecto: bool = False) -> bool:
    return os.getenv(nombre, str(defecto)).strip().lower() in {"1", "true", "si", "sí", "yes"}


BASE_URL = os.getenv("BASE_URL", "http://localhost:8001").rstrip("/")
API_URL = f"{BASE_URL}/api/v1"

# Usuario con el que corre la suite. Si el sistema no tiene usuarios todavía,
# la suite lo registra (y queda como admin). Si ya existen usuarios, tiene que
# ser un admin que ya exista.
QA_EMAIL = os.getenv("QA_EMAIL", "qa.admin@sistemacontable.com")
QA_PASSWORD = os.getenv("QA_PASSWORD", "QaAdmin2026!")
QA_NOMBRE = os.getenv("QA_NOMBRE", "QA Automation")

NAVEGADOR = os.getenv("NAVEGADOR", "chrome").lower()  # chrome | edge | firefox
HEADLESS = _bool("HEADLESS", False)
# Opcional: ruta a un ejecutable de Chrome/Chromium distinto al instalado.
CHROME_BINARY = os.getenv("CHROME_BINARY", "")
# Segundos de pausa tras cada acción: útil para que se vea bien en el video.
PAUSA_DEMO = float(os.getenv("PAUSA_DEMO", "0"))
TIMEOUT = int(os.getenv("TIMEOUT", "10"))

DIR_REPORTES = RAIZ / "reports"
DIR_CAPTURAS = DIR_REPORTES / "screenshots"
