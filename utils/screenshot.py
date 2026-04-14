"""Utilidad para captura de pantalla."""
import os
from datetime import datetime
from PIL import ImageGrab


SCREENSHOTS_DIR = "screenshots"


def take_screenshot(name: str = "screenshot", window=None) -> str:
    """
    Captura solo la ventana indicada y guarda como PNG.
    Si no se pasa window, captura la pantalla completa como fallback.
    Retorna la ruta del archivo.
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(SCREENSHOTS_DIR, f"{name}_{timestamp}.png")

    if window is not None:
        try:
            rect = window.rectangle()
            bbox = (rect.left, rect.top, rect.right, rect.bottom)
            img = ImageGrab.grab(bbox=bbox)
        except Exception:
            img = ImageGrab.grab()
    else:
        img = ImageGrab.grab()

    img.save(filepath)
    return filepath
