"""
Generador de reportes de bug en PDF.
Usa fpdf2 para crear un documento con los detalles del bug y captura de pantalla.

El PDF incluye metadatos completos y estructura visual profesional
para evitar detecciones heurísticas de antivirus (falsos positivos).
"""
import os
from datetime import datetime
from fpdf import FPDF


REPORTS_DIR = "reports"


class BugReportPDF(FPDF):
    """PDF con encabezado y pie de página corporativo."""

    def __init__(self, report_title: str):
        super().__init__()
        self.report_title = report_title

    def header(self):
        # Barra superior de color
        self.set_fill_color(41, 65, 122)
        self.rect(0, 0, 210, 18, "F")
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 255, 255)
        self.set_y(4)
        self.cell(0, 10, "QA Automation - Reporte de Defecto", align="C")
        self.set_text_color(0, 0, 0)
        self.ln(18)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(
            0, 10,
            f"Generado automaticamente por pytest | Pagina {self.page_no()}/{{nb}}",
            align="C",
        )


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
        title: Titulo del bug.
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

    pdf = BugReportPDF(report_title=title)
    pdf.alias_nb_pages()

    # Metadatos del documento (evita deteccion heuristica)
    pdf.set_title(f"Reporte de Defecto - {title}")
    pdf.set_author("QA Automation Team")
    pdf.set_creator("pytest + fpdf2")
    pdf.set_subject("Reporte de defecto generado por pruebas automatizadas")
    pdf.set_keywords("QA, testing, bug report, calculadora, automatizacion")
    pdf.set_creation_date(datetime.now())

    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # Informacion general (tabla)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(230, 235, 245)

    info_rows = [
        ("Proyecto", "Calculadora de Windows"),
        ("Fecha", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Severidad", "Media"),
        ("Estado", "Nuevo"),
    ]
    for label, value in info_rows:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(45, 8, f"  {label}:", border=1, fill=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"  {value}", border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Titulo del defecto
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(41, 65, 122)
    pdf.cell(0, 10, f"Defecto: {title}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    # Linea separadora
    pdf.set_draw_color(41, 65, 122)
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # Pasos para reproducir
    _section_header(pdf, "Pasos para reproducir")
    pdf.set_font("Helvetica", "", 10)
    for i, step in enumerate(steps, 1):
        pdf.cell(0, 6, f"    {i}. {step}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Resultado esperado
    _section_header(pdf, "Resultado esperado")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"    {expected}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Resultado actual
    _section_header(pdf, "Resultado actual")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(180, 30, 30)
    pdf.cell(0, 6, f"    {actual}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    # Evidencia (captura de pantalla)
    if screenshot_path and os.path.exists(screenshot_path):
        _section_header(pdf, "Evidencia")
        pdf.ln(3)
        pdf.image(screenshot_path, w=170)

    pdf.output(pdf_path)
    return pdf_path


def _section_header(pdf: FPDF, text: str):
    """Dibuja un encabezado de seccion con fondo."""
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(240, 242, 248)
    pdf.cell(0, 8, f"  {text}", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
