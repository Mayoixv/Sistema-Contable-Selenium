"""HU-01 — Inicio de sesión."""

import pytest

from config import settings
from utils import datos

pytestmark = pytest.mark.hu("HU-01 Login")


# ----------------------------- Camino feliz ------------------------------- #
@pytest.mark.tipo("feliz")
def test_tc01_login_credenciales_validas(login_page, evidencia):
    """TC-01: con email y contraseña válidos entra al sistema y ve su nombre."""
    login_page.iniciar_sesion(settings.QA_EMAIL, settings.QA_PASSWORD)

    assert login_page.sesion_iniciada()
    assert settings.QA_NOMBRE in login_page.nombre_en_cabecera()
    assert "/cuentas" in login_page.driver.current_url
    evidencia("sesion iniciada")


@pytest.mark.tipo("feliz")
def test_tc02_cerrar_sesion(login_page, evidencia):
    """TC-02: al pulsar Salir vuelve a la pantalla de login."""
    login_page.iniciar_sesion(settings.QA_EMAIL, settings.QA_PASSWORD)
    assert login_page.sesion_iniciada()
    evidencia("antes de salir")

    login_page.cerrar_sesion()

    assert login_page.en_pantalla_login()


# ---------------------------- Pruebas negativas --------------------------- #
@pytest.mark.tipo("negativa")
def test_tc03_password_incorrecta(login_page, evidencia):
    """TC-03: contraseña incorrecta muestra error y no entra."""
    login_page.iniciar_sesion(settings.QA_EMAIL, "ClaveIncorrecta123")

    assert "Email o contraseña incorrectos" in login_page.texto_error()
    assert not login_page.sesion_iniciada()
    evidencia("error credenciales")


@pytest.mark.tipo("negativa")
def test_tc04_usuario_inexistente(login_page, evidencia):
    """TC-04: un email que no está registrado no puede entrar."""
    login_page.iniciar_sesion(f"no.existe.{datos.CORRIDA}@sistemacontable.com", "CualquierClave1")

    assert "Email o contraseña incorrectos" in login_page.texto_error()
    evidencia("error usuario inexistente")


@pytest.mark.tipo("negativa")
@pytest.mark.parametrize(
    "email, password, campo, motivo",
    [
        ("", "", "email", "vacio"),
        (settings.QA_EMAIL, "", "password", "vacio"),
        ("correo-sin-arroba", "Clave12345", "email", "tipo"),
    ],
    ids=["campos-vacios", "password-vacia", "email-formato-invalido"],
)
def test_tc05_validaciones_formulario(login_page, evidencia, email, password, campo, motivo):
    """TC-05: campos vacíos o email mal formado bloquean el envío del formulario."""
    login_page.iniciar_sesion(email, password)

    elemento = login_page.campo_email() if campo == "email" else login_page.campo_password()
    validacion = login_page.validacion_html5(elemento)
    assert validacion[motivo], f"Se esperaba validación '{motivo}' en {campo}: {validacion}"
    assert login_page.en_pantalla_login()
    evidencia(f"validacion {campo} {motivo}")


# ---------------------------- Pruebas de límites -------------------------- #
@pytest.fixture
def usuario_limite(api):
    """Crea usuarios con contraseñas de 8 (mínimo) y 72 (máximo) caracteres."""
    creados = []

    def _crear(largo: int) -> tuple[str, str]:
        email = f"qa.limite{largo}.{datos.CORRIDA}@sistemacontable.com"
        password = ("Aa1" + "x" * largo)[:largo]
        r = api.registrar(email, f"QA Limite {largo}", password, rol="lector")
        if r.status_code != 201:
            pytest.skip(f"No se pudo crear el usuario de prueba ({r.status_code}): ¿el usuario QA es admin?")
        creados.append(r.json()["id"])
        return email, password

    yield _crear
    for uid in creados:
        api.eliminar_usuario(uid)


@pytest.mark.tipo("limites")
@pytest.mark.parametrize("largo", [8, 72], ids=["password-minima-8", "password-maxima-72"])
def test_tc06_password_en_los_limites(login_page, evidencia, usuario_limite, largo):
    """TC-06: entra con contraseñas de exactamente 8 y 72 caracteres."""
    email, password = usuario_limite(largo)

    login_page.iniciar_sesion(email, password)

    assert login_page.sesion_iniciada()
    evidencia(f"login con password de {largo}")


@pytest.mark.tipo("limites")
def test_tc07_password_un_caracter_menos(login_page, evidencia, usuario_limite):
    """TC-07: la contraseña correcta sin su último carácter (7 de 8) es rechazada."""
    email, password = usuario_limite(8)

    login_page.iniciar_sesion(email, password[:-1])

    assert "Email o contraseña incorrectos" in login_page.texto_error()
    evidencia("password de 7 rechazada")


@pytest.mark.tipo("limites")
def test_tc08_email_en_mayusculas(login_page, evidencia):
    """TC-08: el email no distingue mayúsculas/minúsculas."""
    login_page.iniciar_sesion(settings.QA_EMAIL.upper(), settings.QA_PASSWORD)

    assert login_page.sesion_iniciada()
    evidencia("login con email en mayusculas")
