# Automatización de la Calculadora de Windows

Proyecto de automatización de pruebas para la Calculadora de Windows usando **Python**, **pytest** y **pywinauto** (UI Automation).

## Requisitos

- Windows 10/11
- Python 3.11+
- Calculadora de Windows instalada (viene por defecto)

## Estructura del Proyecto

```
├── conftest.py              # Fixtures de pytest (inicio/cierre de la calculadora)
├── pytest.ini               # Configuración de pytest
├── requirements.txt         # Dependencias
├── pages/
│   └── calculator_page.py   # Page Object de la calculadora
├── tests/
│   └── test_calculator.py   # Suite de tests
├── utils/
│   ├── screenshot.py        # Captura de pantalla (solo ventana de la calculadora)
│   ├── bug_report.py        # Generador de reportes PDF
│   ├── jira_report.py       # Reporte de bug en JIRA
│   ├── azure_devops_report.py # Reporte de bug en Azure DevOps Boards
│   └── email_report.py      # Reporte de bug por email
├── screenshots/             # Capturas generadas (auto-creado)
└── reports/                 # Reportes PDF generados (auto-creado)
```

## Instalación

```bash
# Crear entorno virtual
python -m venv venv
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

## Ejecución

```bash
# Ejecutar todos los tests
python -m pytest

# Ejecutar con output detallado
python -m pytest -v

# Ejecutar un test específico
python -m pytest tests/test_calculator.py::TestCalculadora::test_02_suma_9_mas_3
```

## Flujo de Pruebas

| # | Test | Descripción |
|---|------|-------------|
| 1 | `test_01_modo_estandar` | Verifica que la calculadora inicia en modo Estándar |
| 2 | `test_02_suma_9_mas_3` | Realiza `9 + 3 =` y valida que el display muestra `12` |
| 3 | `test_03_clear` | Presiona Clear y valida que el display muestra `0` |
| 4 | `test_04_division_por_cero_error` | Realiza `5 / 0 =` y valida mensaje "Cannot divide by zero" |
| 5 | `test_05_division_por_cero_resultado_cero` | Realiza `6 / 0 =` y valida que muestre `0` |

## Reporte de Bug

El test 5 (`6 / 0 =` debería mostrar `0`) está diseñado para fallar, ya que la calculadora muestra un error de división por cero en lugar de `0`.

Cuando falla, automáticamente ejecuta las 4 opciones de reporte (las que no tengan credenciales configuradas simplemente retornan un mensaje de error sin interrumpir la ejecución):

### Opción 1: PDF (siempre funciona)
Genera un PDF en `reports/` con título, pasos, resultado esperado vs. actual y captura de pantalla. No requiere configuración.

### Opción 2: JIRA
Crea un issue tipo Bug en JIRA. Requiere variables de entorno:
```
JIRA_BASE_URL=https://tu-empresa.atlassian.net
JIRA_USER=tu-email@empresa.com
JIRA_API_TOKEN=tu-api-token
JIRA_PROJECT=CALC
```

### Opción 3: Azure DevOps Boards
Crea un Work Item tipo Bug en Azure DevOps. Requiere variables de entorno:
```
AZURE_DEVOPS_ORG=tu-organizacion
AZURE_DEVOPS_PROJECT=MiProyecto
AZURE_DEVOPS_PAT=tu-personal-access-token
```

### Opción 4: Email
Envía el bug por email con captura adjunta. Requiere variables de entorno:
```
EMAIL_SMTP_HOST=smtp.gmail.com
EMAIL_SMTP_PORT=587
EMAIL_FROM=tu-email@gmail.com
EMAIL_PASSWORD=tu-app-password
EMAIL_TO=destinatario@empresa.com
```

En todos los casos se incluyen los pasos para reproducir y la captura de pantalla de la calculadora.

## Tecnologías

- **pytest**: Framework de testing
- **pywinauto**: Automatización de UI nativa de Windows (backend UIA)
- **Pillow**: Captura de pantalla
- **fpdf2**: Generación de reportes PDF

## Notas

- La calculadora se abre y cierra automáticamente al ejecutar los tests.
- Los tests se ejecutan en orden secuencial (test_01 → test_05).
- El idioma de la calculadora depende del idioma del sistema operativo. Los tests soportan tanto inglés como español.
- pywinauto usa el backend **UIA** (UI Automation) para interactuar con la calculadora, que es una app UWP/WinUI.
