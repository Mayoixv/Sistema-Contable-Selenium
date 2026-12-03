# Sistema Contable — Pruebas automatizadas con Selenium

Suite de pruebas end-to-end en **Python + Selenium WebDriver + pytest** (sin Selenium IDE)
para [Sistema Contable](https://github.com/Mayoixv/Sistema-Contable): login y CRUD del
**Plan de cuentas**.

- Patrón **Page Object Model** (`pages/`).
- **34 casos** (41 ejecuciones con los parametrizados): camino feliz, negativas y límites
  para Login, Crear, Consultar, Editar y Eliminar.
- **Reporte HTML** automático (`reports/reporte.html`) con columnas de historia y tipo de prueba.
- **Capturas automáticas** de cada escenario: van incrustadas en el reporte y además se
  guardan en `reports/screenshots/<test>/`.
- Cada test crea sus propios datos (prefijo `QA`) y los borra al terminar.

Historias de usuario y criterios: [`docs/historias_usuario.md`](docs/historias_usuario.md)
(el tablero oficial está en Jira).

## Estructura

```
config/settings.py           Configuración (lee .env)
pages/                       Page Objects
  base_page.py               Esperas explícitas y helpers comunes
  login_page.py              Pantalla de login
  plan_cuentas_page.py       Plan de cuentas (CRUD)
utils/
  driver_factory.py          Crea Chrome / Edge / Firefox
  screenshots.py             Capturas organizadas por test
  api_client.py              Prepara y limpia datos de prueba vía API
  datos.py                   Datos únicos por ejecución
tests/
  conftest.py                Fixtures, capturas automáticas y reporte HTML
  test_hu01_login.py         HU-01 Login
  test_hu02_crear_cuenta.py  HU-02 Crear
  test_hu03_consultar_cuentas.py  HU-03 Leer
  test_hu04_editar_cuenta.py HU-04 Actualizar
  test_hu05_eliminar_cuenta.py    HU-05 Eliminar
```

## Requisitos

- Python 3.10+
- Google Chrome (o Edge / Firefox)
- Sistema Contable corriendo en `http://localhost:8001`

## Ejecutar

1. Levanta la aplicación (en el repo de Sistema Contable):

   ```bash
   docker compose up -d --build
   ```

2. Instala las dependencias de la suite:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows  (Linux/Mac: source .venv/bin/activate)
   pip install -r requirements.txt
   ```

3. Configura el usuario:

   ```bash
   copy .env.example .env          # Linux/Mac: cp .env.example .env
   ```

   - Base de datos vacía: no cambies nada, la suite registra `qa.admin@sistemacontable.com` como admin.
   - Ya tienes usuarios: pon en `QA_EMAIL` / `QA_PASSWORD` los datos de un **admin**.

4. Corre las pruebas:

   ```bash
   pytest
   ```

   Solo una historia: `pytest tests/test_hu02_crear_cuenta.py`
   Solo un tipo: `pytest -k limites`

## Ver el reporte

Abre `reports/reporte.html` en el navegador. Cada fila muestra la historia, el tipo de prueba
y la descripción; al expandirla aparecen las capturas de ese escenario.

```bash
start reports\reporte.html       # Windows
xdg-open reports/reporte.html    # Linux
```

## Opciones (.env)

| Variable | Uso |
|---|---|
| `BASE_URL` | URL de la app (por defecto `http://localhost:8001`) |
| `NAVEGADOR` | `chrome`, `edge` o `firefox` |
| `HEADLESS` | `true` para correr sin ventana |
| `PAUSA_DEMO` | segundos de pausa entre acciones (ej. `0.7` para grabar el video) |
| `CHROME_BINARY` | ruta a un Chrome distinto al instalado (opcional) |

Selenium Manager descarga el driver del navegador automáticamente.
