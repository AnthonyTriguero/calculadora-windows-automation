"""
Tests automatizados para la Calculadora de Windows.

Flujo:
1. Iniciar la Calculadora y verificar modo Estándar.
2. Realizar 9 + 3 = y validar resultado 12.
3. Limpiar (Clear).
4. Realizar 5 / 0 = y validar mensaje de error.
5. Realizar 6 / 0 = y validar que muestra 0.
   - Si falla, generar reporte de bug en PDF con captura de pantalla.
6. Cerrar la aplicación.
"""
import pytest
from pages.calculator_page import CalculatorPage, ACCESSIBILITY_ID
from utils.screenshot import take_screenshot
from utils.bug_report import create_bug_report_pdf
from utils.jira_report import report_bug_jira


class TestCalculadora:
    """Suite de tests para la Calculadora de Windows."""

    @pytest.fixture(autouse=True)
    def setup(self, calc_driver):
        """Inicializa el Page Object para cada test."""
        self.calc = CalculatorPage(calc_driver)
        self.driver = calc_driver

    # ------------------------------------------------------------------ #
    # Test 1 – Verificar modo Estándar
    # ------------------------------------------------------------------ #
    def test_01_modo_estandar(self):
        """Verifica que la calculadora inicia en modo Estándar."""
        try:
            header = self.driver.find_element(ACCESSIBILITY_ID, "Header")
            header_text = header.text
        except Exception:
            header_text = self.driver.title

        assert any(
            keyword in header_text.lower()
            for keyword in ["standard", "estándar", "estandar", "calculadora", "calculator"]
        ), f"La calculadora no está en modo Estándar. Header: '{header_text}'"

    # ------------------------------------------------------------------ #
    # Test 2 – Operación 9 + 3 = 12
    # ------------------------------------------------------------------ #
    def test_02_suma_9_mas_3(self):
        """Realiza 9 + 3 = y valida que el display muestra 12."""
        self.calc.press_digit("9")
        self.calc.press_operator("+")
        self.calc.press_digit("3")
        self.calc.press_operator("=")

        display = self.calc.get_display_text()
        assert "12" in display, f"Se esperaba '12' en el display, pero se obtuvo: '{display}'"

    # ------------------------------------------------------------------ #
    # Test 3 – Limpiar display
    # ------------------------------------------------------------------ #
    def test_03_clear(self):
        """Limpia la operación anterior con Clear."""
        self.calc.press_clear()
        display = self.calc.get_display_text()
        assert "0" in display, f"Después de Clear se esperaba '0', pero se obtuvo: '{display}'"

    # ------------------------------------------------------------------ #
    # Test 4 – División por cero: 5 / 0 = (error)
    # ------------------------------------------------------------------ #
    def test_04_division_por_cero_error(self):
        """Realiza 5 / 0 = y valida que muestra mensaje de error."""
        self.calc.press_digit("5")
        self.calc.press_operator("/")
        self.calc.press_digit("0")
        self.calc.press_operator("=")

        display = self.calc.get_display_text()
        error_keywords = [
            "cannot divide by zero",
            "no se puede dividir entre cero",
            "divide by zero",
            "dividir por cero",
            "result is undefined",
            "indefinido",
        ]
        has_error = any(kw in display.lower() for kw in error_keywords)
        assert has_error, (
            f"Se esperaba un mensaje de error de división por cero, "
            f"pero el display muestra: '{display}'"
        )

    # ------------------------------------------------------------------ #
    # Test 5 – Segunda división por cero: 6 / 0 = (espera 0)
    # ------------------------------------------------------------------ #
    def test_05_division_por_cero_resultado_cero(self):
        """
        Realiza 6 / 0 = y valida que el display muestre 0.
        Si falla, genera un reporte de bug en PDF con captura de pantalla.
        """
        self.calc.press_clear()
        self.calc.press_digit("6")
        self.calc.press_operator("/")
        self.calc.press_digit("0")
        self.calc.press_operator("=")

        display = self.calc.get_display_text()

        display_shows_zero = False
        for token in display.split():
            if token.strip() == "0":
                display_shows_zero = True
                break

        if not display_shows_zero:
            screenshot_path = take_screenshot("bug_division_por_cero", driver=self.driver)

            bug_title = "6 / 0 no muestra 0 como resultado"
            bug_steps = [
                "Abrir la Calculadora de Windows en modo Estandar.",
                "Presionar Clear (C) para limpiar el display.",
                "Presionar 6.",
                "Presionar / (dividir).",
                "Presionar 0.",
                "Presionar = (igual).",
            ]
            bug_expected = "El display deberia mostrar '0' como resultado."
            bug_actual = f"El display muestra: '{display}'"

            report_results = {}

            pdf_path = create_bug_report_pdf(
                title=bug_title,
                steps=bug_steps,
                expected=bug_expected,
                actual=bug_actual,
                screenshot_path=screenshot_path,
            )
            report_results["pdf"] = pdf_path

            jira_result = report_bug_jira(
                title=bug_title,
                steps=bug_steps,
                expected=bug_expected,
                actual=bug_actual,
                screenshot_path=screenshot_path,
            )
            report_results["jira"] = jira_result

            pytest.fail(
                f"FALLO: Se esperaba '0' en el display pero se obtuvo: '{display}'.\n"
                f"Screenshot: {screenshot_path}\n"
                f"Reportes generados: {report_results}"
            )
