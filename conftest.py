"""
Fixtures compartidos para los tests de la Calculadora de Windows.
Usa pywinauto con backend UIA para interactuar con la app nativa.
"""
import subprocess
import time
import pytest
from pywinauto import Desktop


@pytest.fixture(scope="session")
def calc_app():
    """Inicia la Calculadora de Windows y retorna el wrapper del window principal."""
    # Lanzar la calculadora
    subprocess.Popen("calc.exe")
    time.sleep(2)

    desktop = Desktop(backend="uia")
    # Conectar a la ventana de la calculadora
    calc_window = desktop.window(title_re=".*Calculadora.*|.*Calculator.*")
    calc_window.wait("visible", timeout=10)

    yield calc_window

    # Cerrar la calculadora al finalizar
    try:
        calc_window.close()
    except Exception:
        pass
