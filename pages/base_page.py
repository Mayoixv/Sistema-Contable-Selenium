"""Page base: esperas explícitas y helpers comunes a todas las páginas."""

import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import settings


class BasePage:
    MENSAJE_ERROR = (By.CSS_SELECTOR, "p.error")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, settings.TIMEOUT)

    # --- Navegación ---
    def abrir(self, ruta: str = "/") -> None:
        self.driver.get(f"{settings.BASE_URL}{ruta}")
        self._pausa()

    # --- Esperas ---
    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def clicable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def existe(self, locator, timeout: float = 2) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def desaparece(self, locator, timeout: float | None = None) -> bool:
        try:
            WebDriverWait(self.driver, timeout or settings.TIMEOUT).until(
                EC.invisibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    # --- Acciones ---
    def click(self, locator) -> None:
        self.clicable(locator).click()
        self._pausa()

    def escribir(self, locator, texto: str) -> None:
        """Limpia y escribe. Ctrl+A + Supr en vez de .clear(): los inputs
        controlados de React no se enteran del .clear() de Selenium."""
        campo = self.visible(locator)
        campo.send_keys(Keys.CONTROL, "a")
        campo.send_keys(Keys.DELETE)
        if texto:
            campo.send_keys(texto)
        self._pausa()

    # --- Lectura ---
    def texto_error(self) -> str:
        return self.visible(self.MENSAJE_ERROR).text

    def validacion_html5(self, elemento) -> dict:
        """Estado de validación nativa del navegador (required, type=email...)."""
        return self.driver.execute_script(
            "const v = arguments[0].validity;"
            "return {valido: v.valid, vacio: v.valueMissing, tipo: v.typeMismatch,"
            " mensaje: arguments[0].validationMessage};",
            elemento,
        )

    def _pausa(self) -> None:
        if settings.PAUSA_DEMO:
            time.sleep(settings.PAUSA_DEMO)
