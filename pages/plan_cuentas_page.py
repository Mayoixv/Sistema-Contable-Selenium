"""Page Object del Plan de cuentas (el CRUD de la aplicación)."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


def _campo_en(form_xpath: str, etiqueta: str, tag: str = "input"):
    """Input/select dentro del <label> cuyo texto empieza por `etiqueta`."""
    return (By.XPATH, f"{form_xpath}//label[starts-with(normalize-space(.), '{etiqueta}')]//{tag}")


class PlanCuentasPage(BasePage):
    RUTA = "/cuentas"
    TITULO = (By.XPATH, "//h2[normalize-space()='Plan de cuentas']")
    CARGANDO = (By.XPATH, "//p[normalize-space()='Cargando…']")
    TABLA = (By.CSS_SELECTOR, "div.tarjeta table")

    # --- Formulario "Nueva cuenta" ---
    BOTON_NUEVA = (By.XPATH, "//button[normalize-space()='Nueva cuenta']")
    _F_NUEVA = "//form[contains(@class,'formulario-inline')]"
    FORM_NUEVA = (By.XPATH, _F_NUEVA)
    N_CODIGO = _campo_en(_F_NUEVA, "Código")
    N_NOMBRE = _campo_en(_F_NUEVA, "Nombre")
    N_TIPO = _campo_en(_F_NUEVA, "Tipo", "select")
    N_PADRE = _campo_en(_F_NUEVA, "Cuenta padre", "select")
    N_CREAR = (By.XPATH, f"{_F_NUEVA}//button[@type='submit']")
    N_CANCELAR = (By.XPATH, f"{_F_NUEVA}//button[normalize-space()='Cancelar']")
    N_ERROR = (By.XPATH, f"{_F_NUEVA}//p[contains(@class,'error')]")

    # --- Formulario de edición (fila desplegable) ---
    _F_EDITAR = "//form[contains(@class,'editor-cuenta')]"
    FORM_EDITAR = (By.XPATH, _F_EDITAR)
    E_CODIGO = _campo_en(_F_EDITAR, "Código")
    E_NOMBRE = _campo_en(_F_EDITAR, "Nombre")
    E_DESCRIPCION = _campo_en(_F_EDITAR, "Descripción")
    E_ACTIVA = (By.XPATH, f"{_F_EDITAR}//input[@type='checkbox']")
    E_GUARDAR = (By.XPATH, f"{_F_EDITAR}//button[@type='submit']")
    E_CANCELAR = (By.XPATH, f"{_F_EDITAR}//button[normalize-space()='Cancelar']")
    E_ERROR = (By.XPATH, f"{_F_EDITAR}//p[contains(@class,'error')]")

    # Error de acciones sobre la tabla (ej. eliminar una cuenta con hijas).
    ERROR_ACCION = (By.XPATH, "//section/p[contains(@class,'error')]")

    # ------------------------------------------------------------------ #
    def cargar(self) -> "PlanCuentasPage":
        self.abrir(self.RUTA)
        self.esperar_carga()
        return self

    def esperar_carga(self) -> None:
        self.visible(self.TITULO)
        self.desaparece(self.CARGANDO)

    # --- Localizadores dinámicos por código de cuenta ---
    @staticmethod
    def _fila(codigo: str):
        return (By.XPATH, f"//tbody/tr[td[1]//strong[normalize-space()='{codigo}']]")

    def fila(self, codigo: str):
        return self.visible(self._fila(codigo))

    def existe_cuenta(self, codigo: str, timeout: float = 3) -> bool:
        return self.existe(self._fila(codigo), timeout=timeout)

    def cuenta_eliminada(self, codigo: str) -> bool:
        return self.desaparece(self._fila(codigo))

    def datos_fila(self, codigo: str) -> dict:
        celdas = self.fila(codigo).find_elements(By.TAG_NAME, "td")
        # textContent y no .text: las etiquetas usan text-transform (MAYÚSCULAS)
        # y .text devuelve el texto ya transformado por el CSS.
        def txt(celda):
            return " ".join(celda.get_attribute("textContent").split())

        return {
            "cuenta": txt(celdas[0]),
            "tipo": txt(celdas[1]),
            "naturaleza": txt(celdas[2]),
            "uso": txt(celdas[3]),
        }

    def sangria_px(self, codigo: str) -> float:
        span = self.fila(codigo).find_element(By.XPATH, "./td[1]/span")
        return float(span.value_of_css_property("padding-left").replace("px", "") or 0)

    def codigos_en_orden(self) -> list[str]:
        return [e.text for e in self.driver.find_elements(By.XPATH, "//tbody/tr/td[1]//strong")]

    # --- C: Crear ---
    def abrir_formulario_nueva(self) -> None:
        self.click(self.BOTON_NUEVA)
        self.visible(self.FORM_NUEVA)

    def llenar_nueva(self, codigo: str, nombre: str, tipo: str = "activo", padre: str | None = None) -> None:
        self.escribir(self.N_CODIGO, codigo)
        self.escribir(self.N_NOMBRE, nombre)
        Select(self.visible(self.N_TIPO)).select_by_value(tipo)
        if padre:
            # Las opciones se ven como "1.1 — Activo corriente".
            Select(self.visible(self.N_PADRE)).select_by_visible_text(padre)
        self._pausa()

    def enviar_nueva(self) -> None:
        self.click(self.N_CREAR)

    def crear_cuenta(self, codigo: str, nombre: str, tipo: str = "activo", padre: str | None = None) -> None:
        self.abrir_formulario_nueva()
        self.llenar_nueva(codigo, nombre, tipo, padre)
        self.enviar_nueva()

    def formulario_nueva_abierto(self) -> bool:
        return self.existe(self.FORM_NUEVA, timeout=1)

    def formulario_nueva_cerrado(self) -> bool:
        return self.desaparece(self.FORM_NUEVA)

    def error_nueva(self) -> str:
        return self.visible(self.N_ERROR).text

    # --- U: Actualizar ---
    def abrir_edicion(self, codigo: str) -> None:
        boton = self.fila(codigo).find_element(By.XPATH, ".//button[normalize-space()='Editar']")
        boton.click()
        self.visible(self.FORM_EDITAR)
        self._pausa()

    def editar(self, codigo: str | None = None, nombre: str | None = None,
               descripcion: str | None = None, activa: bool | None = None) -> None:
        if codigo is not None:
            self.escribir(self.E_CODIGO, codigo)
        if nombre is not None:
            self.escribir(self.E_NOMBRE, nombre)
        if descripcion is not None:
            self.escribir(self.E_DESCRIPCION, descripcion)
        if activa is not None:
            check = self.visible(self.E_ACTIVA)
            if check.is_selected() != activa:
                check.click()
                self._pausa()

    def guardar_edicion(self) -> None:
        self.click(self.E_GUARDAR)

    def cancelar_edicion(self) -> None:
        self.click(self.E_CANCELAR)

    def formulario_edicion_cerrado(self) -> bool:
        return self.desaparece(self.FORM_EDITAR)

    def error_edicion(self) -> str:
        return self.visible(self.E_ERROR).text

    # --- D: Eliminar ---
    def pulsar_eliminar(self, codigo: str) -> None:
        boton = self.fila(codigo).find_element(By.XPATH, ".//button[normalize-space()='Eliminar']")
        boton.click()

    def confirmar_dialogo(self, aceptar: bool = True) -> str:
        """Responde el window.confirm() y devuelve su texto."""
        alerta = self.wait.until(EC.alert_is_present())
        texto = alerta.text
        self._pausa()
        alerta.accept() if aceptar else alerta.dismiss()
        return texto

    def error_accion(self) -> str:
        return self.visible(self.ERROR_ACCION).text

    # --- R: Leer / navegar ---
    def ver_mayor(self, codigo: str) -> None:
        self.fila(codigo).find_element(By.XPATH, ".//button[normalize-space()='Ver mayor']").click()
        self._pausa()

    def plegar(self, codigo: str) -> None:
        self.fila(codigo).find_element(By.CSS_SELECTOR, "button.chevron").click()
        self._pausa()
