"""HU-04 — Editar cuenta contable (U del CRUD)."""

import pytest

from utils import datos

pytestmark = pytest.mark.hu("HU-04 Editar cuenta")


@pytest.fixture
def cuenta(api, limpiar_cuentas):
    codigo = datos.codigo()
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, "QA Cuenta a editar")
    return codigo


# ----------------------------- Camino feliz ------------------------------- #
@pytest.mark.tipo("feliz")
def test_tc22_editar_nombre_y_descripcion(plan_cuentas, api, cuenta, evidencia):
    """TC-22: cambia nombre y descripción y se reflejan en la tabla y en la base."""
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(nombre="QA Caja chica", descripcion="Fondo para gastos menores")
    evidencia("edicion lista")

    plan_cuentas.guardar_edicion()

    assert plan_cuentas.formulario_edicion_cerrado()
    assert "QA Caja chica" in plan_cuentas.datos_fila(cuenta)["cuenta"]
    assert api.buscar_por_codigo(cuenta)["descripcion"] == "Fondo para gastos menores"
    evidencia("cambios guardados")


@pytest.mark.tipo("feliz")
def test_tc23_desactivar_cuenta(plan_cuentas, cuenta, evidencia):
    """TC-23: al desmarcar 'Activa' la cuenta queda marcada como inactiva."""
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(activa=False)
    plan_cuentas.guardar_edicion()

    assert plan_cuentas.formulario_edicion_cerrado()
    assert "inactiva" in plan_cuentas.datos_fila(cuenta)["uso"]
    evidencia("cuenta inactiva")


# ---------------------------- Pruebas negativas --------------------------- #
@pytest.mark.tipo("negativa")
def test_tc24_nombre_vacio(plan_cuentas, cuenta, evidencia):
    """TC-24: no se puede guardar con el nombre vacío."""
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(nombre="")
    plan_cuentas.guardar_edicion()

    validacion = plan_cuentas.validacion_html5(plan_cuentas.visible(plan_cuentas.E_NOMBRE))
    assert validacion["vacio"], validacion
    evidencia("nombre obligatorio")


@pytest.mark.tipo("negativa")
def test_tc25_codigo_duplicado_al_editar(plan_cuentas, api, cuenta, evidencia, limpiar_cuentas):
    """TC-25: cambiar el código por uno que ya usa otra cuenta se rechaza."""
    otra = datos.codigo("X")
    limpiar_cuentas.append(otra)
    api.crear_cuenta(otra, "QA Otra cuenta")
    plan_cuentas.cargar()

    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(codigo=otra)
    plan_cuentas.guardar_edicion()

    assert "código duplicado" in plan_cuentas.error_edicion()
    evidencia("codigo duplicado")


@pytest.mark.tipo("negativa")
def test_tc26_cancelar_no_guarda(plan_cuentas, api, cuenta, evidencia):
    """TC-26: si se cancela la edición, los cambios no se guardan."""
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(nombre="QA Esto no se guarda")
    plan_cuentas.cancelar_edicion()

    assert plan_cuentas.formulario_edicion_cerrado()
    assert "QA Cuenta a editar" in plan_cuentas.datos_fila(cuenta)["cuenta"]
    assert api.buscar_por_codigo(cuenta)["nombre"] == "QA Cuenta a editar"
    evidencia("sin cambios")


# ---------------------------- Pruebas de límites -------------------------- #
@pytest.mark.tipo("limites")
def test_tc27_nombre_150_caracteres(plan_cuentas, cuenta, evidencia):
    """TC-27: acepta un nombre de exactamente 150 caracteres."""
    nombre = datos.texto(150)
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(nombre=nombre)
    plan_cuentas.guardar_edicion()

    assert plan_cuentas.formulario_edicion_cerrado()
    assert nombre in plan_cuentas.datos_fila(cuenta)["cuenta"]
    evidencia("nombre de 150")


@pytest.mark.tipo("limites")
@pytest.mark.parametrize(
    "campo, maximo",
    [("nombre", 150), ("codigo", 20)],
    ids=["nombre-151", "codigo-21"],
)
def test_tc28_excede_maximo_al_editar(plan_cuentas, api, cuenta, evidencia, campo, maximo):
    """TC-28: un nombre de 151 o un código de 21 caracteres se rechazan."""
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    if campo == "nombre":
        plan_cuentas.editar(nombre=datos.texto(151))
    else:
        plan_cuentas.editar(codigo=datos.codigo_de_largo(21))
    plan_cuentas.guardar_edicion()

    error = plan_cuentas.error_edicion()
    assert campo in error and str(maximo) in error, error
    assert api.buscar_por_codigo(cuenta)["nombre"] == "QA Cuenta a editar"
    evidencia(f"{campo} excede {maximo}")


@pytest.mark.tipo("limites")
def test_tc29_codigo_20_caracteres(plan_cuentas, api, cuenta, evidencia, limpiar_cuentas):
    """TC-29: acepta cambiar el código a uno de exactamente 20 caracteres."""
    nuevo = datos.codigo_de_largo(20)
    limpiar_cuentas.append(nuevo)
    plan_cuentas.cargar()
    plan_cuentas.abrir_edicion(cuenta)
    plan_cuentas.editar(codigo=nuevo)
    plan_cuentas.guardar_edicion()

    assert plan_cuentas.formulario_edicion_cerrado()
    assert plan_cuentas.existe_cuenta(nuevo)
    assert api.buscar_por_codigo(nuevo) is not None
    evidencia("codigo de 20")
