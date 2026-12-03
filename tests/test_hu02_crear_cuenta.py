"""HU-02 — Crear cuenta contable (C del CRUD)."""

import pytest

from utils import datos

pytestmark = pytest.mark.hu("HU-02 Crear cuenta")


# ----------------------------- Camino feliz ------------------------------- #
@pytest.mark.tipo("feliz")
def test_tc09_crear_cuenta_raiz(plan_cuentas, evidencia, limpiar_cuentas):
    """TC-09: crea una cuenta raíz de tipo activo; aparece con naturaleza deudora."""
    codigo = datos.codigo()
    limpiar_cuentas.append(codigo)

    plan_cuentas.abrir_formulario_nueva()
    plan_cuentas.llenar_nueva(codigo, "QA Caja general", "activo")
    evidencia("formulario lleno")
    plan_cuentas.enviar_nueva()

    assert plan_cuentas.formulario_nueva_cerrado()
    assert plan_cuentas.existe_cuenta(codigo)
    fila = plan_cuentas.datos_fila(codigo)
    assert "QA Caja general" in fila["cuenta"]
    assert fila["tipo"] == "activo"
    assert fila["naturaleza"] == "deudora"
    assert "detalle" in fila["uso"]
    evidencia("cuenta creada")


@pytest.mark.tipo("feliz")
def test_tc10_crear_cuenta_hija(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-10: crea una subcuenta; el padre pasa a sumaria y la hija queda debajo."""
    padre = datos.codigo("P")
    hija = datos.codigo("H")
    limpiar_cuentas.extend([padre, hija])
    api.crear_cuenta(padre, "QA Pasivo corriente", "pasivo")
    plan_cuentas.cargar()

    plan_cuentas.crear_cuenta(hija, "QA Proveedores", "pasivo", padre=f"{padre} — QA Pasivo corriente")

    assert plan_cuentas.existe_cuenta(hija)
    assert "sumaria" in plan_cuentas.datos_fila(padre)["uso"]
    assert plan_cuentas.datos_fila(hija)["naturaleza"] == "acreedora"
    assert plan_cuentas.sangria_px(hija) > plan_cuentas.sangria_px(padre)
    evidencia("hija bajo el padre")


# ---------------------------- Pruebas negativas --------------------------- #
@pytest.mark.tipo("negativa")
@pytest.mark.parametrize("campo", ["codigo", "nombre"])
def test_tc11_campo_obligatorio_vacio(plan_cuentas, evidencia, campo):
    """TC-11: sin código o sin nombre el formulario no se envía."""
    plan_cuentas.abrir_formulario_nueva()
    codigo = "" if campo == "codigo" else datos.codigo()
    nombre = "" if campo == "nombre" else "QA Sin código"
    plan_cuentas.llenar_nueva(codigo, nombre)
    plan_cuentas.enviar_nueva()

    locator = plan_cuentas.N_CODIGO if campo == "codigo" else plan_cuentas.N_NOMBRE
    validacion = plan_cuentas.validacion_html5(plan_cuentas.visible(locator))
    assert validacion["vacio"], validacion
    assert plan_cuentas.formulario_nueva_abierto()
    evidencia(f"{campo} obligatorio")


@pytest.mark.tipo("negativa")
def test_tc12_codigo_duplicado(plan_cuentas, api, evidencia, limpiar_cuentas):
    """TC-12: un código que ya existe se rechaza con mensaje claro."""
    codigo = datos.codigo()
    limpiar_cuentas.append(codigo)
    api.crear_cuenta(codigo, "QA Original")
    plan_cuentas.cargar()

    plan_cuentas.crear_cuenta(codigo, "QA Duplicada")

    assert f"Ya existe una cuenta con el código '{codigo}'" in plan_cuentas.error_nueva()
    evidencia("codigo duplicado")


# ---------------------------- Pruebas de límites -------------------------- #
@pytest.mark.tipo("limites")
@pytest.mark.parametrize(
    "largo_codigo, largo_nombre",
    [(1, 1), (20, 150)],
    ids=["minimos-1-y-1", "maximos-20-y-150"],
)
def test_tc13_longitudes_validas(plan_cuentas, api, evidencia, limpiar_cuentas, largo_codigo, largo_nombre):
    """TC-13: acepta código de 1 y 20 caracteres y nombre de 1 y 150."""
    codigo = datos.codigo_de_largo(largo_codigo) if largo_codigo > 1 else "Q"
    if largo_codigo == 1 and api.buscar_por_codigo(codigo):
        pytest.skip("El código 'Q' ya existe en la base; no se toca un dato que no es de la suite")
    nombre = datos.texto(largo_nombre)
    limpiar_cuentas.append(codigo)

    plan_cuentas.crear_cuenta(codigo, nombre)

    assert plan_cuentas.existe_cuenta(codigo)
    assert nombre in plan_cuentas.datos_fila(codigo)["cuenta"]
    evidencia(f"codigo {largo_codigo} nombre {largo_nombre}")


@pytest.mark.tipo("limites")
@pytest.mark.parametrize(
    "campo, maximo",
    [("codigo", 20), ("nombre", 150)],
    ids=["codigo-21", "nombre-151"],
)
def test_tc14_longitud_maxima_mas_uno(plan_cuentas, evidencia, limpiar_cuentas, campo, maximo):
    """TC-14: un carácter por encima del máximo (21 / 151) se rechaza."""
    codigo = datos.codigo_de_largo(21) if campo == "codigo" else datos.codigo()
    nombre = datos.texto(151) if campo == "nombre" else "QA Excedida"
    limpiar_cuentas.append(codigo)

    plan_cuentas.crear_cuenta(codigo, nombre)

    error = plan_cuentas.error_nueva()
    assert campo in error and str(maximo) in error, error
    assert not plan_cuentas.existe_cuenta(codigo, timeout=1)
    evidencia(f"{campo} excede {maximo}")
