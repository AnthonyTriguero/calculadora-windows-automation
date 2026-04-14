"""
Page Object para la Calculadora de Windows.
Encapsula la interacción con los controles via Selenium + WinAppDriver.
"""
from selenium.webdriver.common.by import By


# WinAppDriver usa "accessibility id" como locator strategy
ACCESSIBILITY_ID = "accessibility id"


class CalculatorPage:
    """Page Object que abstrae los controles de la Calculadora de Windows."""

    DIGIT_IDS = {
        "0": "num0Button",
        "1": "num1Button",
        "2": "num2Button",
        "3": "num3Button",
        "4": "num4Button",
        "5": "num5Button",
        "6": "num6Button",
        "7": "num7Button",
        "8": "num8Button",
        "9": "num9Button",
    }

    OPERATOR_IDS = {
        "+": "plusButton",
        "-": "minusButton",
        "*": "multiplyButton",
        "/": "divideButton",
        "=": "equalButton",
    }

    def __init__(self, driver):
        self.driver = driver

    def _click_button(self, automation_id: str):
        """Hace clic en un botón por su AutomationId."""
        self.driver.find_element(ACCESSIBILITY_ID, automation_id).click()

    def press_digit(self, digit: str):
        """Presiona un dígito (0-9)."""
        self._click_button(self.DIGIT_IDS[digit])

    def press_operator(self, op: str):
        """Presiona un operador (+, -, *, /, =)."""
        self._click_button(self.OPERATOR_IDS[op])

    def press_clear(self):
        """Presiona el botón Clear (C)."""
        self._click_button("clearButton")

    def get_display_text(self) -> str:
        """Obtiene el texto actual del display de la calculadora."""
        display = self.driver.find_element(ACCESSIBILITY_ID, "CalculatorResults")
        return display.text
