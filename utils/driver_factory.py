"""Crea el WebDriver. Selenium Manager descarga el driver correcto solo."""

from selenium import webdriver

from config import settings


def crear_driver() -> webdriver.Remote:
    nav = settings.NAVEGADOR

    if nav == "firefox":
        opciones = webdriver.FirefoxOptions()
        if settings.HEADLESS:
            opciones.add_argument("-headless")
        driver = webdriver.Firefox(options=opciones)
    else:
        opciones = webdriver.EdgeOptions() if nav == "edge" else webdriver.ChromeOptions()
        if settings.CHROME_BINARY:
            opciones.binary_location = settings.CHROME_BINARY
        if settings.HEADLESS:
            opciones.add_argument("--headless=new")
        opciones.add_argument("--window-size=1440,900")
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
        # Sin el aviso de "guardar contraseña", que tapa la pantalla en el video.
        opciones.add_experimental_option(
            "prefs",
            {"credentials_enable_service": False, "profile.password_manager_enabled": False},
        )
        driver = webdriver.Edge(options=opciones) if nav == "edge" else webdriver.Chrome(options=opciones)

    driver.set_window_size(1440, 900)
    return driver
