"""Generadores de datos de prueba únicos por ejecución."""

import random
import string
import time

# Identificador corto de la corrida: evita choques con datos de corridas previas.
CORRIDA = time.strftime("%H%M%S")


def codigo(sufijo: str = "") -> str:
    """Código de cuenta único, siempre por debajo de 20 caracteres."""
    azar = "".join(random.choices(string.digits, k=3))
    return f"QA{CORRIDA}{azar}{sufijo}"[:20]


def texto(longitud: int, prefijo: str = "QA ") -> str:
    """Texto de longitud exacta, para pruebas de límites."""
    if longitud <= len(prefijo):
        return "N" * longitud
    return (prefijo + "X" * longitud)[:longitud]


def codigo_de_largo(longitud: int) -> str:
    """Código único de longitud exacta (para límite 20 / 21)."""
    base = f"QA{CORRIDA}" + "".join(random.choices(string.digits, k=30))
    return base[:longitud]
