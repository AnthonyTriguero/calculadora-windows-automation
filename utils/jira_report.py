"""
Reportar bug en JIRA via REST API.
Requiere configurar las variables de entorno:
  - JIRA_BASE_URL  (ej: https://tu-empresa.atlassian.net)
  - JIRA_USER      (email del usuario)
  - JIRA_API_TOKEN (token generado en Atlassian)
  - JIRA_PROJECT   (clave del proyecto, ej: CALC)
"""
import os
import json
import base64
import urllib.request
import urllib.error


def report_bug_jira(
    title: str,
    steps: list[str],
    expected: str,
    actual: str,
    screenshot_path: str | None = None,
) -> dict:
    """
    Crea un issue tipo Bug en JIRA con los detalles y adjunta la captura.

    Returns:
        dict con 'key' e 'id' del issue creado, o 'error' si falla.
    """
    base_url = os.environ.get("JIRA_BASE_URL", "")
    user = os.environ.get("JIRA_USER", "")
    token = os.environ.get("JIRA_API_TOKEN", "")
    project = os.environ.get("JIRA_PROJECT", "CALC")

    if not all([base_url, user, token]):
        return {"error": "Variables de entorno JIRA no configuradas (JIRA_BASE_URL, JIRA_USER, JIRA_API_TOKEN)"}

    # Construir descripción
    steps_text = "\n".join(f"# {s}" for s in steps)
    description = (
        f"*Pasos para reproducir:*\n{steps_text}\n\n"
        f"*Resultado esperado:*\n{expected}\n\n"
        f"*Resultado actual:*\n{actual}"
    )

    payload = {
        "fields": {
            "project": {"key": project},
            "summary": title,
            "description": description,
            "issuetype": {"name": "Bug"},
        }
    }

    # Crear el issue
    auth = base64.b64encode(f"{user}:{token}".encode()).decode()
    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json",
    }

    try:
        req = urllib.request.Request(
            f"{base_url}/rest/api/2/issue",
            data=json.dumps(payload).encode(),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())

        # Adjuntar screenshot si existe
        if screenshot_path and os.path.exists(screenshot_path):
            _attach_file_jira(base_url, auth, result["key"], screenshot_path)

        return {"key": result.get("key"), "id": result.get("id"), "url": f"{base_url}/browse/{result.get('key')}"}

    except urllib.error.HTTPError as e:
        return {"error": f"JIRA API error {e.code}: {e.read().decode()}"}
    except Exception as e:
        return {"error": str(e)}


def _attach_file_jira(base_url: str, auth: str, issue_key: str, filepath: str):
    """Adjunta un archivo a un issue de JIRA."""
    filename = os.path.basename(filepath)
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"

    with open(filepath, "rb") as f:
        file_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + file_data + f"\r\n--{boundary}--\r\n".encode()

    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "X-Atlassian-Token": "no-check",
    }

    req = urllib.request.Request(
        f"{base_url}/rest/api/2/issue/{issue_key}/attachments",
        data=body,
        headers=headers,
        method="POST",
    )
    urllib.request.urlopen(req)
