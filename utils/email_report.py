"""
Reportar bug por email usando SMTP.
Requiere configurar las variables de entorno:
  - EMAIL_SMTP_HOST  (ej: smtp.gmail.com)
  - EMAIL_SMTP_PORT  (ej: 587)
  - EMAIL_FROM       (email del remitente)
  - EMAIL_PASSWORD   (contraseña o app password)
  - EMAIL_TO         (email del destinatario)
"""
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage


def report_bug_email(
    title: str,
    steps: list[str],
    expected: str,
    actual: str,
    screenshot_path: str | None = None,
) -> dict:
    """
    Envía un email con el reporte del bug y la captura adjunta.

    Returns:
        dict con 'sent': True/False y 'message' o 'error'.
    """
    smtp_host = os.environ.get("EMAIL_SMTP_HOST", "")
    smtp_port = int(os.environ.get("EMAIL_SMTP_PORT", "587"))
    email_from = os.environ.get("EMAIL_FROM", "")
    email_pass = os.environ.get("EMAIL_PASSWORD", "")
    email_to = os.environ.get("EMAIL_TO", "")

    if not all([smtp_host, email_from, email_pass, email_to]):
        return {"error": "Variables de entorno de email no configuradas (EMAIL_SMTP_HOST, EMAIL_FROM, EMAIL_PASSWORD, EMAIL_TO)"}

    # Construir cuerpo HTML
    steps_html = "".join(f"<li>{s}</li>" for s in steps)
    body = f"""
    <h2>Bug Report: {title}</h2>
    <p><b>Aplicacion:</b> Calculadora de Windows</p>
    <h3>Pasos para reproducir:</h3>
    <ol>{steps_html}</ol>
    <h3>Resultado esperado:</h3>
    <p>{expected}</p>
    <h3>Resultado actual:</h3>
    <p>{actual}</p>
    """

    if screenshot_path and os.path.exists(screenshot_path):
        body += '<h3>Captura de pantalla:</h3><p><img src="cid:screenshot"></p>'

    msg = MIMEMultipart("related")
    msg["Subject"] = f"[BUG] {title}"
    msg["From"] = email_from
    msg["To"] = email_to
    msg.attach(MIMEText(body, "html"))

    # Adjuntar screenshot
    if screenshot_path and os.path.exists(screenshot_path):
        with open(screenshot_path, "rb") as f:
            img = MIMEImage(f.read(), name=os.path.basename(screenshot_path))
            img.add_header("Content-ID", "<screenshot>")
            msg.attach(img)

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(email_from, email_pass)
            server.send_message(msg)
        return {"sent": True, "message": f"Email enviado a {email_to}"}
    except Exception as e:
        return {"error": str(e)}
