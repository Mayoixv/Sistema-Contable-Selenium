"""Capturas de pantalla automáticas, guardadas en carpetas por test."""

import re
from datetime import datetime
from pathlib import Path

from config import settings


def _limpiar(texto: str) -> str:
    return re.sub(r"[^\w\-]+", "_", texto).strip("_")[:120]


def tomar_captura(driver, nombre_test: str, paso: str) -> Path:
    """Guarda reports/screenshots/<test>/<hora>_<paso>.png y devuelve la ruta."""
    carpeta = settings.DIR_CAPTURAS / _limpiar(nombre_test)
    carpeta.mkdir(parents=True, exist_ok=True)
    hora = datetime.now().strftime("%H%M%S_%f")[:-3]
    ruta = carpeta / f"{hora}_{_limpiar(paso)}.png"
    driver.save_screenshot(str(ruta))
    return ruta
