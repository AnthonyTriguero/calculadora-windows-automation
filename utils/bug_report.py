"""
Generador de reportes de bug en PDF.
Usa fpdf2 para crear un documento con los detalles del bug y captura de pantalla.
"""
import os
from datetime import datetime
from fpdf import FPDF


REPORTS_DIR = "reports"


def create_bug_report_pdf(
    title: str,
    steps: list[str],
    expected: str,
    actual: str,
    screenshot_path: str | None = None,
) -> str:
    """
    Crea un PDF con el reporte del bug.

    Args:
        title: Título del bug.
        steps: Lista de pasos para reproducir.
        expected: Resultado esperado.
        actual: Resultado actual.
        screenshot_path: Ruta a la captura de pantalla (opcional).

    Returns:
        Ruta al archivo PDF generado.
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = os.path.join(REPORTS_DIR, f"bug_report_{timestamp}.pdf")

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Título
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Bug Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    # Metadata
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Aplicacion: Calculadora de Windows", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Título del bug
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, f"Titulo: {title}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Pasos para reproducir
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Pasos para reproducir:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for i, step in enumerate(steps, 1):
        pdf.cell(0, 6, f"  {i}. {step}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Resultado esperado
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Resultado esperado:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, f"  {expected}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Resultado actual
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Resultado actual:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, f"  {actual}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Captura de pantalla
    if screenshot_path and os.path.exists(screenshot_path):
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Captura de pantalla:", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        pdf.image(screenshot_path, w=170)

    pdf.output(pdf_path)
    return pdf_path
