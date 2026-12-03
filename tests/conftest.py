"""Fixtures compartidas, capturas automáticas y personalización del reporte HTML."""

import base64

import pytest

from config import settings
from pages.login_page import LoginPage
from pages.plan_cuentas_page import PlanCuentasPage
from utils.api_client import ApiClient
from utils.driver_factory import crear_driver
from utils.screenshots import tomar_captura

TIPOS = {"feliz": "Camino feliz", "negativa": "Prueba negativa", "limites": "Prueba de límites"}


# --------------------------------------------------------------------------- #
# Datos y usuario de la suite
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="session")
def admin_token() -> str:
    """Token del usuario QA. Si el sistema está vacío, lo registra (queda admin)."""
    token = ApiClient.login(settings.QA_EMAIL, settings.QA_PASSWORD)
    if token is None:
        r = ApiClient().registrar(settings.QA_EMAIL, settings.QA_NOMBRE, settings.QA_PASSWORD)
        if r.status_code != 201:
            pytest.exit(
                "No se pudo iniciar sesión con QA_EMAIL/QA_PASSWORD y el sistema ya tiene "
                "usuarios. Pon en .env el email y la contraseña de un usuario admin existente.",
                returncode=2,
            )
        token = ApiClient.login(settings.QA_EMAIL, settings.QA_PASSWORD)
    return token


@pytest.fixture(scope="session")
def api(admin_token) -> ApiClient:
    return ApiClient(admin_token)


@pytest.fixture
def limpiar_cuentas(api):
    """Registra códigos creados en el test y los borra al terminar (hijas primero)."""
    codigos: list[str] = []
    yield codigos
    cuentas = {c["codigo"]: c for c in api.listar_cuentas()}
    for cod in sorted(codigos, key=lambda c: -cuentas.get(c, {}).get("nivel", 0)):
        if cod in cuentas:
            api.eliminar_cuenta(cuentas[cod]["id"])


# --------------------------------------------------------------------------- #
# Navegador y páginas
# --------------------------------------------------------------------------- #
@pytest.fixture
def driver(request):
    drv = crear_driver()
    request.node._capturas = []
    yield drv
    drv.quit()


@pytest.fixture
def evidencia(request, driver):
    """Uso: evidencia("despues de guardar") -> captura que va al reporte."""

    def _capturar(paso: str) -> None:
        ruta = tomar_captura(driver, request.node.name, paso)
        request.node._capturas.append((paso, ruta))

    return _capturar


@pytest.fixture
def login_page(driver, admin_token) -> LoginPage:
    return LoginPage(driver).cargar()


@pytest.fixture
def plan_cuentas(driver, admin_token) -> PlanCuentasPage:
    """Sesión iniciada por la interfaz y parado en el Plan de cuentas."""
    LoginPage(driver).cargar().iniciar_sesion(settings.QA_EMAIL, settings.QA_PASSWORD)
    assert LoginPage(driver).sesion_iniciada(), "No se pudo iniciar sesión con el usuario QA"
    return PlanCuentasPage(driver).cargar()


# --------------------------------------------------------------------------- #
# Captura final de cada escenario + adjuntos en el reporte HTML
# --------------------------------------------------------------------------- #
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    hu = item.get_closest_marker("hu")
    tipo = item.get_closest_marker("tipo")
    report.historia = hu.args[0] if hu else ""
    report.tipo_prueba = TIPOS.get(tipo.args[0], tipo.args[0]) if tipo else ""
    report.descripcion = (item.function.__doc__ or "").strip().splitlines()[0] if item.function.__doc__ else ""

    driver = item.funcargs.get("driver")
    capturas = getattr(item, "_capturas", None)
    if driver is None or capturas is None:
        return
    # Captura del estado final en la fase "call", o en "setup" si falló ahí.
    if report.when == "call" or (report.when == "setup" and report.failed):
        estado = "FALLO" if report.failed else "OK"
        try:
            ruta = tomar_captura(driver, item.name, f"final_{estado}")
            capturas.append((f"Estado final ({estado})", ruta))
        except Exception:  # el navegador pudo haberse caído
            pass

        pytest_html = item.config.pluginmanager.getplugin("html")
        extras = getattr(report, "extras", [])
        for paso, ruta in capturas:
            contenido = base64.b64encode(ruta.read_bytes()).decode()
            extras.append(pytest_html.extras.png(contenido, paso))
        report.extras = extras


def pytest_html_report_title(report):
    report.title = "Sistema Contable — Pruebas automatizadas con Selenium"


def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Historia</th>")
    cells.insert(2, "<th>Tipo de prueba</th>")
    cells.insert(3, "<th>Descripción</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(1, f"<td>{getattr(report, 'historia', '')}</td>")
    cells.insert(2, f"<td>{getattr(report, 'tipo_prueba', '')}</td>")
    cells.insert(3, f"<td>{getattr(report, 'descripcion', '')}</td>")


def pytest_configure(config):
    try:  # datos que se muestran en la sección "Environment" del reporte
        from pytest_metadata.plugin import metadata_key

        config.stash[metadata_key]["Aplicación"] = settings.BASE_URL
        config.stash[metadata_key]["Navegador"] = settings.NAVEGADOR
    except (ImportError, KeyError):
        pass
