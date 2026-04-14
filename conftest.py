"""
Fixtures compartidos para los tests de la Calculadora de Windows.
Usa Selenium + WinAppDriver para interactuar con la app nativa.

WinAppDriver usa JSON Wire Protocol. Se parchea Selenium 4 para
convertir las respuestas ELEMENT al formato W3C que espera.
"""
import pytest
from selenium.webdriver import Remote
from selenium.webdriver.common.options import ArgOptions
from selenium.webdriver.remote.command import Command


WINAPPDRIVER_URL = "http://127.0.0.1:4723"

W3C_ELEMENT_KEY = "element-6066-11e4-a52e-4f735466cecf"

DESIRED_CAPS = {
    "app": "Microsoft.WindowsCalculator_8wekyb3d8bbwe!App",
    "platformName": "Windows",
    "deviceName": "WindowsPC",
}


class WinAppDriverOptions(ArgOptions):
    def to_capabilities(self):
        return DESIRED_CAPS.copy()


# Parchear _unwrap_value para reconocer JSON Wire Protocol element refs
_original_unwrap = Remote._unwrap_value


def _patched_unwrap(self, value):
    if isinstance(value, dict) and "ELEMENT" in value and W3C_ELEMENT_KEY not in value:
        value[W3C_ELEMENT_KEY] = value["ELEMENT"]
    return _original_unwrap(self, value)


Remote._unwrap_value = _patched_unwrap


@pytest.fixture(scope="session")
def calc_driver():
    """Inicia la Calculadora de Windows via WinAppDriver."""
    options = WinAppDriverOptions()

    original_start = Remote.start_session

    def patched_start(self, caps):
        response = self.execute(
            Command.NEW_SESSION,
            {"desiredCapabilities": caps},
        )
        self.session_id = response.get("sessionId") or (
            response.get("value", {}).get("sessionId") if isinstance(response.get("value"), dict) else None
        )
        self.caps = response.get("value", response)

    Remote.start_session = patched_start
    try:
        driver = Remote(
            command_executor=WINAPPDRIVER_URL,
            options=options,
        )
    finally:
        Remote.start_session = original_start

    driver.implicitly_wait(5)

    yield driver

    driver.quit()
