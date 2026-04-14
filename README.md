# Automatización de la Calculadora de Windows

Proyecto de automatización de pruebas para la Calculadora de Windows usando **Python**, **pytest**, **Selenium** y **WinAppDriver**.

## Requisitos previos

- Windows 10/11
- Python 3.11+
- Calculadora de Windows instalada (viene por defecto)

## Estructura del Proyecto

```
├── conftest.py              # Fixtures de pytest (sesión WinAppDriver + parches de compatibilidad)
├── pytest.ini               # Configuración de pytest
├── requirements.txt         # Dependencias
├── pages/
│   └── calculator_page.py   # Page Object de la calculadora
├── tests/
│   └── test_calculator.py   # Suite de tests (5 casos)
├── utils/
│   ├── screenshot.py        # Captura de pantalla via driver
│   ├── bug_report.py        # Generador de reportes PDF
│   └── jira_report.py       # Reporte de bug en JIRA (opcional)
├── screenshots/             # Capturas generadas (auto-creado)
└── reports/                 # Reportes PDF generados (auto-creado)
```

## Instalación paso a paso

### 1. Activar Modo Desarrollador en Windows

El Modo Desarrollador es obligatorio para que WinAppDriver funcione.

**Opción A — Desde Configuración:**

Ir a **Configuración → Sistema → Para programadores** (Windows 11) o **Configuración → Actualización y seguridad → Para programadores** (Windows 10) y activar **Modo de programador**.

**Opción B — Desde PowerShell (como Administrador):**

Si no encuentras la opción en Configuración, abre PowerShell como Administrador y ejecuta:

```powershell
reg add "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock" /t REG_DWORD /f /v "AllowDevelopmentWithoutDevLicense" /d "1"
```

Para verificar que se activó:

```powershell
reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock" /v AllowDevelopmentWithoutDevLicense
```

Debe mostrar `0x1`.

### 2. Instalar WinAppDriver

1. Descargar el instalador `.msi` desde: https://github.com/microsoft/WinAppDriver/releases
2. Ejecutar el instalador (ruta por defecto: `C:\Program Files\Windows Application Driver\`)
3. Verificar la instalación:

```powershell
Test-Path "C:\Program Files\Windows Application Driver\WinAppDriver.exe"
# Debe devolver: True
```

### 3. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución de los tests

### Paso 1 — Iniciar WinAppDriver

Abrir una terminal como **Administrador** y ejecutar:

```bash
"C:\Program Files\Windows Application Driver\WinAppDriver.exe"
```

Debe mostrar:
```
Windows Application Driver listening for requests at: http://127.0.0.1:4723
```

Dejar esta terminal abierta.

### Paso 2 — Ejecutar los tests

En otra terminal (con el entorno virtual activado):

```bash
# Ejecutar todos los tests
python -m pytest

# Con output detallado
python -m pytest -v

# Un test específico
python -m pytest tests/test_calculator.py::TestCalculadora::test_02_suma_9_mas_3
```

## Flujo de Pruebas

| # | Test | Descripción | Resultado esperado |
|---|------|-------------|--------------------|
| 1 | `test_01_modo_estandar` | Verifica que la calculadora inicia en modo Estándar | PASS |
| 2 | `test_02_suma_9_mas_3` | Realiza `9 + 3 =` y valida resultado `12` | PASS |
| 3 | `test_03_clear` | Presiona Clear y valida que el display muestra `0` | PASS |
| 4 | `test_04_division_por_cero_error` | Realiza `5 / 0 =` y valida mensaje de error | PASS |
| 5 | `test_05_division_por_cero_resultado_cero` | Realiza `6 / 0 =` y valida que muestre `0` | FAIL (por diseño) |

## Reporte de Bug automático

El test 5 está diseñado para fallar: espera que `6 / 0` muestre `0`, pero la calculadora muestra "No se puede dividir entre cero". Cuando falla, genera automáticamente:

- **Screenshot** en `screenshots/` con captura de la ventana de la calculadora
- **PDF** en `reports/` con título, pasos para reproducir, resultado esperado vs. actual y la captura de pantalla
- **JIRA** (opcional) crea un issue tipo Bug con captura adjunta si se configuran las variables de entorno:

```
JIRA_BASE_URL=https://tu-empresa.atlassian.net
JIRA_USER=tu-email@empresa.com
JIRA_API_TOKEN=tu-api-token
JIRA_PROJECT=CALC
```

## Nota técnica: compatibilidad Selenium 4 + WinAppDriver

WinAppDriver usa el protocolo **JSON Wire Protocol** (legacy), mientras que Selenium 4 y Appium-Python-Client 4.x usan el protocolo **W3C WebDriver**. Esto causa dos incompatibilidades:

1. **Creación de sesión**: WinAppDriver espera `{"desiredCapabilities": {...}}` pero Selenium 4 envía `{"capabilities": {"alwaysMatch": {...}}}`.
2. **Element references**: WinAppDriver devuelve `{"ELEMENT": "id"}` pero Selenium 4 espera `{"element-6066-11e4-a52e-4f735466cecf": "id"}`.

El archivo `conftest.py` resuelve ambos problemas con parches mínimos:
- `start_session` se parchea temporalmente para enviar `desiredCapabilities`.
- `_unwrap_value` se parchea para convertir las referencias `ELEMENT` al formato W3C, permitiendo que `find_element()` devuelva objetos `WebElement` funcionales.

## Tecnologías

| Librería | Versión | Uso |
|----------|---------|-----|
| pytest | 8.3.4 | Framework de testing |
| Appium-Python-Client | 4.5.0 | Dependencia (locator strategies) |
| selenium | 4.27.1 | Driver remoto para WinAppDriver |
| Pillow | ≥11.2.1 | Fallback para capturas de pantalla |
| fpdf2 | 2.8.2 | Generación de reportes PDF |
| WinAppDriver | 1.2.1+ | Driver de Windows (UI Automation) |

## Antivirus y reportes PDF

Los reportes PDF generados automáticamente incluyen metadatos completos (autor, título, asunto, keywords, fecha de creación), encabezado corporativo con colores, tabla de información estructurada y pie de página con numeración. Esta estructura profesional evita que motores heurísticos de antivirus (como Kaspersky) los clasifiquen como phishing (`HEUR:Hoax.PDF.Phish.gen`).

Si aun así tu antivirus detecta los PDFs como amenaza, agrega la carpeta `reports/` como exclusión en la configuración del antivirus.

## Troubleshooting

| Error | Causa | Solución |
|-------|-------|----------|
| `ConnectionRefusedError` en puerto 4723 | WinAppDriver no está corriendo | Iniciar WinAppDriver como Administrador |
| `Developer mode is not enabled` | Modo Desarrollador desactivado | Activar via Configuración o registro (ver paso 1) |
| `Bad capabilities` | Formato de capabilities incorrecto | Verificar que se usa el `conftest.py` con los parches |
| `'dict' object has no attribute 'click'` | Falta el parche de `_unwrap_value` | Verificar que `conftest.py` tiene el parche de JSON Wire → W3C |
| `Element not found` | AutomationIds diferentes por idioma | Los IDs usados son estándar para la calculadora en cualquier idioma |
| Puerto 4723 ocupado | Otro proceso usa el puerto | Cerrar el proceso o cambiar `WINAPPDRIVER_URL` en `conftest.py` |
| Antivirus detecta PDF como amenaza | Falso positivo heurístico | Excluir la carpeta `reports/` en el antivirus |
