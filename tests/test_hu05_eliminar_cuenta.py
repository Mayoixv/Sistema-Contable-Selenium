"""HU-05 — Eliminar cuenta contable (D del CRUD)."""

import pytest

from utils import datos

pytestmark = pytest.mark.hu("HU-05 Eliminar cuenta")


@pytest.fixture
def padre_con_hija(api, limpiar_cuentas):
    padre, hija = datos.codigo("P"), datos.codigo("H")
    limpiar_cuentas.extend([padre, hija])
    cp = api.crear_cuenta(padre, "QA Padre", "gasto")
    api.crear_cuenta(hija, "QA Hija", "gasto", cp["id"])
    return padre, hija


# ----------------------------- Camino feliz ------------------------------- #
@pytest.mark.tipo("feliz")
def test_tc30_eliminar_cuenta_sin_hijas(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-30: eliminar una cuenta hoja, confirmando, la quita del plan."""
    codigo = datos.codigo()
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, "QA Para eliminar")
    plan_cuentas.cargar()
    evidencia("antes de eliminar")

    plan_cuentas.pulsar_eliminar(codigo)
    texto = plan_cuentas.confirmar_dialogo(aceptar=True)

    assert codigo in texto
    assert plan_cuentas.cuenta_eliminada(codigo)
    assert api.buscar_por_codigo(codigo) is None
    evidencia("cuenta eliminada")


# ---------------------------- Pruebas negativas --------------------------- #
@pytest.mark.tipo("negativa")
def test_tc31_cancelar_confirmacion(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-31: si se cancela el diálogo de confirmación la cuenta no se borra."""
    codigo = datos.codigo()
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, "QA No borrar")
    plan_cuentas.cargar()

    plan_cuentas.pulsar_eliminar(codigo)
    plan_cuentas.confirmar_dialogo(aceptar=False)

    assert plan_cuentas.existe_cuenta(codigo)
    assert api.buscar_por_codigo(codigo) is not None
    evidencia("cuenta sigue existiendo")


@pytest.mark.tipo("negativa")
def test_tc32_no_elimina_cuenta_con_hijas(plan_cuentas, api, padre_con_hija, evidencia):
    """TC-32: una cuenta con subcuentas no se puede eliminar."""
    padre, _ = padre_con_hija
    plan_cuentas.cargar()

    plan_cuentas.pulsar_eliminar(padre)
    plan_cuentas.confirmar_dialogo(aceptar=True)

    assert "tiene cuentas hijas y no puede eliminarse" in plan_cuentas.error_accion()
    assert plan_cuentas.existe_cuenta(padre)
    evidencia("rechazo por hijas")


# ---------------------------- Pruebas de límites -------------------------- #
@pytest.mark.tipo("limites")
def test_tc33_padre_se_elimina_al_quedar_sin_hijas(plan_cuentas, api, padre_con_hija, evidencia):
    """TC-33: con 1 hija se rechaza; al borrar esa hija (0 hijas) el padre sí se elimina."""
    padre, hija = padre_con_hija
    plan_cuentas.cargar()

    plan_cuentas.pulsar_eliminar(padre)          # 1 hija -> rechazo
    plan_cuentas.confirmar_dialogo()
    assert "hijas" in plan_cuentas.error_accion()
    evidencia("con 1 hija rechazado")

    plan_cuentas.pulsar_eliminar(hija)           # quedan 0 hijas
    plan_cuentas.confirmar_dialogo()
    assert plan_cuentas.cuenta_eliminada(hija)

    plan_cuentas.pulsar_eliminar(padre)          # ahora sí
    plan_cuentas.confirmar_dialogo()
    assert plan_cuentas.cuenta_eliminada(padre)
    evidencia("padre eliminado con 0 hijas")


@pytest.mark.tipo("limites")
def test_tc34_eliminar_cuenta_con_textos_maximos(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-34: se elimina una cuenta con código de 20 y nombre de 150 caracteres."""
    codigo = datos.codigo_de_largo(20)
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, datos.texto(150))
    plan_cuentas.cargar()

    plan_cuentas.pulsar_eliminar(codigo)
    plan_cuentas.confirmar_dialogo()

    assert plan_cuentas.cuenta_eliminada(codigo)
    evidencia("eliminada cuenta de textos maximos")
