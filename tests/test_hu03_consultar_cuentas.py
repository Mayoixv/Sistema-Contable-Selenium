"""HU-03 — Consultar el plan de cuentas (R del CRUD)."""

import pytest

from config import settings
from pages.login_page import LoginPage
from pages.plan_cuentas_page import PlanCuentasPage
from utils import datos

pytestmark = pytest.mark.hu("HU-03 Consultar cuentas")


@pytest.fixture
def jerarquia(api, limpiar_cuentas):
    """Árbol de 3 niveles creado por API: abuelo > padre > hoja."""
    a, p, h = datos.codigo("A"), datos.codigo("B"), datos.codigo("C")
    limpiar_cuentas.extend([a, p, h])
    ca = api.crear_cuenta(a, "QA Activo", "activo")
    cp = api.crear_cuenta(p, "QA Activo corriente", "activo", ca["id"])
    ch = api.crear_cuenta(h, "QA Banco", "activo", cp["id"])
    return {"abuelo": a, "padre": p, "hoja": h, "id_hoja": ch["id"]}


# ----------------------------- Camino feliz ------------------------------- #
@pytest.mark.tipo("feliz")
def test_tc15_listar_cuentas_con_jerarquia(plan_cuentas, jerarquia, evidencia):
    """TC-15: las cuentas se ven en árbol, con tipo, naturaleza y uso correctos."""
    plan_cuentas.cargar()

    orden = plan_cuentas.codigos_en_orden()
    assert orden.index(jerarquia["abuelo"]) < orden.index(jerarquia["padre"]) < orden.index(jerarquia["hoja"])
    assert "sumaria" in plan_cuentas.datos_fila(jerarquia["padre"])["uso"]
    hoja = plan_cuentas.datos_fila(jerarquia["hoja"])
    assert hoja["tipo"] == "activo" and hoja["naturaleza"] == "deudora" and "detalle" in hoja["uso"]
    assert plan_cuentas.sangria_px(jerarquia["abuelo"]) < plan_cuentas.sangria_px(jerarquia["padre"]) \
        < plan_cuentas.sangria_px(jerarquia["hoja"])
    evidencia("arbol de cuentas")


@pytest.mark.tipo("feliz")
def test_tc16_ver_libro_mayor_de_cuenta(plan_cuentas, jerarquia, evidencia):
    """TC-16: 'Ver mayor' en una cuenta de detalle abre su libro mayor."""
    plan_cuentas.cargar()

    plan_cuentas.ver_mayor(jerarquia["hoja"])

    plan_cuentas.wait.until(lambda d: f"/libro-mayor/{jerarquia['id_hoja']}" in d.current_url)
    evidencia("libro mayor")


# ---------------------------- Pruebas negativas --------------------------- #
@pytest.mark.tipo("negativa")
def test_tc17_sin_sesion_no_ve_cuentas(driver, evidencia):
    """TC-17: entrar directo a /cuentas sin sesión muestra el login."""
    PlanCuentasPage(driver).abrir("/cuentas")

    assert LoginPage(driver).en_pantalla_login()
    assert not PlanCuentasPage(driver).existe(PlanCuentasPage.TITULO, timeout=1)
    evidencia("redirigido a login")


@pytest.mark.tipo("negativa")
def test_tc18_token_invalido(driver, evidencia):
    """TC-18: con un token falso guardado, el sistema lo descarta y pide login."""
    pagina = PlanCuentasPage(driver)
    pagina.abrir("/")
    driver.execute_script("localStorage.setItem('sistema-contable:token', 'token.falso.123')")
    pagina.abrir("/cuentas")

    assert LoginPage(driver).en_pantalla_login()
    evidencia("token invalido descartado")


@pytest.mark.tipo("negativa")
def test_tc19_lector_no_puede_modificar(driver, api, evidencia):
    """TC-19: un usuario con rol lector ve el plan pero sin botones de escritura."""
    email = f"qa.lector.{datos.CORRIDA}@sistemacontable.com"
    r = api.registrar(email, "QA Lector", "LectorQa2026", rol="lector")
    if r.status_code != 201:
        pytest.skip("No se pudo crear el usuario lector (¿el usuario QA es admin?)")
    try:
        login = LoginPage(driver).cargar()
        login.iniciar_sesion(email, "LectorQa2026")
        assert login.sesion_iniciada()
        assert "lector" in login.nombre_en_cabecera().lower()
        pagina = PlanCuentasPage(driver).cargar()

        assert not pagina.existe(pagina.BOTON_NUEVA, timeout=1)
        assert not pagina.existe(("xpath", "//button[normalize-space()='Eliminar']"), timeout=1)
        evidencia("vista de solo lectura")
    finally:
        api.eliminar_usuario(r.json()["id"])


# ---------------------------- Pruebas de límites -------------------------- #
@pytest.mark.tipo("limites")
def test_tc20_textos_en_longitud_maxima_se_muestran_completos(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-20: una cuenta con código de 20 y nombre de 150 se muestra sin recortes."""
    codigo, nombre = datos.codigo_de_largo(20), datos.texto(150)
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, nombre)

    plan_cuentas.cargar()

    texto = plan_cuentas.datos_fila(codigo)["cuenta"]
    assert codigo in texto and nombre in texto
    evidencia("textos al maximo")


@pytest.mark.tipo("limites")
def test_tc21_plegar_arbol_oculta_todos_los_niveles(plan_cuentas, jerarquia, evidencia):
    """TC-21: al plegar la raíz se ocultan los niveles 2 y 3; al desplegar vuelven."""
    plan_cuentas.cargar()

    plan_cuentas.plegar(jerarquia["abuelo"])
    assert not plan_cuentas.existe_cuenta(jerarquia["padre"], timeout=1)
    assert not plan_cuentas.existe_cuenta(jerarquia["hoja"], timeout=1)
    evidencia("arbol plegado")

    plan_cuentas.plegar(jerarquia["abuelo"])
    assert plan_cuentas.existe_cuenta(jerarquia["hoja"])
    evidencia("arbol desplegado")
