"""Page Object de la pantalla de inicio de sesión."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    FORM = (By.CSS_SELECTOR, "form.login-form")
    EMAIL = (By.CSS_SELECTOR, "form.login-form input[type='email']")
    PASSWORD = (By.CSS_SELECTOR, "form.login-form input[type='password']")
    BOTON_ENTRAR = (By.CSS_SELECTOR, "form.login-form button[type='submit']")

    # Elementos que solo existen con la sesión iniciada.
    USUARIO_CABECERA = (By.CSS_SELECTOR, "header .usuario")
    BOTON_SALIR = (By.XPATH, "//header//button[normalize-space()='Salir']")

    def cargar(self) -> "LoginPage":
        self.abrir("/")
        self.visible(self.FORM)
        return self

    def iniciar_sesion(self, email: str, password: str) -> None:
        self.escribir(self.EMAIL, email)
        self.escribir(self.PASSWORD, password)
        self.click(self.BOTON_ENTRAR)

    def sesion_iniciada(self) -> bool:
        return self.existe(self.BOTON_SALIR, timeout=6)

    def en_pantalla_login(self) -> bool:
        return self.existe(self.FORM, timeout=4)

    def nombre_en_cabecera(self) -> str:
        return self.visible(self.USUARIO_CABECERA).text

    def cerrar_sesion(self) -> None:
        self.click(self.BOTON_SALIR)

    def campo_email(self):
        return self.visible(self.EMAIL)

    def campo_password(self):
        return self.visible(self.PASSWORD)
