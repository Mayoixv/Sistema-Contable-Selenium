"""Cliente HTTP mínimo para preparar y limpiar datos de prueba.

Solo se usa para precondiciones (crear un padre, un usuario de prueba) y para
borrar lo que la suite creó. La acción que se prueba siempre pasa por la
interfaz con Selenium.
"""

import requests

from config import settings


class ApiClient:
    def __init__(self, token: str | None = None):
        self.s = requests.Session()
        if token:
            self.s.headers["Authorization"] = f"Bearer {token}"

    # --- Autenticación ---
    @staticmethod
    def login(email: str, password: str) -> str | None:
        r = requests.post(
            f"{settings.API_URL}/auth/login",
            data={"username": email, "password": password},
            timeout=10,
        )
        return r.json()["access_token"] if r.ok else None

    def registrar(self, email: str, nombre: str, password: str, rol: str | None = None):
        cuerpo = {"email": email, "nombre": nombre, "password": password}
        if rol:
            cuerpo["rol"] = rol
        return self.s.post(f"{settings.API_URL}/auth/registrar", json=cuerpo, timeout=10)

    def eliminar_usuario(self, usuario_id: int) -> None:
        self.s.delete(f"{settings.API_URL}/usuarios/{usuario_id}", timeout=10)

    # --- Cuentas ---
    def crear_cuenta(self, codigo: str, nombre: str, tipo: str = "activo", padre_id: int | None = None) -> dict:
        r = self.s.post(
            f"{settings.API_URL}/cuentas/",
            json={"codigo": codigo, "nombre": nombre, "tipo": tipo, "padre_id": padre_id},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()

    def listar_cuentas(self) -> list[dict]:
        r = self.s.get(f"{settings.API_URL}/cuentas/", params={"limit": 1000}, timeout=10)
        r.raise_for_status()
        return r.json()

    def buscar_por_codigo(self, codigo: str) -> dict | None:
        return next((c for c in self.listar_cuentas() if c["codigo"] == codigo), None)

    def eliminar_cuenta(self, cuenta_id: int) -> None:
        self.s.delete(f"{settings.API_URL}/cuentas/{cuenta_id}", timeout=10)
