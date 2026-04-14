"""
Page Object para la Calculadora de Windows.
Encapsula la interacción con los controles UIA de la calculadora.
"""
import time


class CalculatorPage:
    """Page Object que abstrae los controles de la Calculadora de Windows."""

    # Mapeo de dígitos a AutomationId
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

    # Mapeo de operadores a AutomationId
    OPERATOR_IDS = {
        "+": "plusButton",
        "-": "minusButton",
        "*": "multiplyButton",
        "/": "divideButton",
        "=": "equalButton",
    }

    def __init__(self, window):
        self.window = window

    def _click_button(self, automation_id: str):
        """Hace clic en un botón por su AutomationId."""
        btn = self.window.child_window(auto_id=automation_id, control_type="Button")
        btn.wait("visible", timeout=5)
        btn.click_input()
        time.sleep(0.3)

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
        display = self.window.child_window(auto_id="CalculatorResults")
        display.wait("visible", timeout=5)
        raw = display.element_info.name
        # El display muestra algo como "Display is 12" o "La pantalla muestra 12"
        return raw
