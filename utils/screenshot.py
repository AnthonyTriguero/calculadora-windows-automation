"""Utilidad para captura de pantalla via Appium driver."""
import os
from datetime import datetime


SCREENSHOTS_DIR = "screenshots"


def take_screenshot(name: str = "screenshot", driver=None) -> str:
    """
    Captura la pantalla usando el driver de Appium y guarda como PNG.
    Si no se pasa driver, usa Pillow como fallback.
    Retorna la ruta del archivo.
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(SCREENSHOTS_DIR, f"{name}_{timestamp}.png")

    if driver is not None:
        driver.save_screenshot(filepath)
    else:
        from PIL import ImageGrab
        img = ImageGrab.grab()
        img.save(filepath)

    return filepath
