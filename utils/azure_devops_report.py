"""
Reportar bug en Azure DevOps Boards via REST API.
Requiere configurar las variables de entorno:
  - AZURE_DEVOPS_ORG      (ej: tu-organizacion)
  - AZURE_DEVOPS_PROJECT  (ej: MiProyecto)
  - AZURE_DEVOPS_PAT      (Personal Access Token)
"""
import os
import json
import base64
import urllib.request
import urllib.error


def report_bug_azure_devops(
    title: str,
    steps: list[str],
    expected: str,
    actual: str,
    screenshot_path: str | None = None,
) -> dict:
    """
    Crea un Work Item tipo Bug en Azure DevOps Boards.

    Returns:
        dict con 'id' y 'url' del work item creado, o 'error' si falla.
    """
    org = os.environ.get("AZURE_DEVOPS_ORG", "")
    project = os.environ.get("AZURE_DEVOPS_PROJECT", "")
    pat = os.environ.get("AZURE_DEVOPS_PAT", "")

    if not all([org, project, pat]):
        return {"error": "Variables de entorno Azure DevOps no configuradas (AZURE_DEVOPS_ORG, AZURE_DEVOPS_PROJECT, AZURE_DEVOPS_PAT)"}

    steps_html = "".join(f"<li>{s}</li>" for s in steps)
    repro_steps = (
        f"<b>Pasos para reproducir:</b><ol>{steps_html}</ol>"
        f"<b>Resultado esperado:</b><p>{expected}</p>"
        f"<b>Resultado actual:</b><p>{actual}</p>"
    )

    payload = [
        {"op": "add", "path": "/fields/System.Title", "value": title},
        {"op": "add", "path": "/fields/Microsoft.VSTS.TCM.ReproSteps", "value": repro_steps},
    ]

    auth = base64.b64encode(f":{pat}".encode()).decode()
    base_url = f"https://dev.azure.com/{org}/{project}/_apis/wit/workitems/$Bug?api-version=7.0"
    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json-patch+json",
    }

    try:
        req = urllib.request.Request(
            base_url,
            data=json.dumps(payload).encode(),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())

        wi_id = result.get("id")
        wi_url = result.get("_links", {}).get("html", {}).get("href", "")

        # Adjuntar screenshot si existe
        if screenshot_path and os.path.exists(screenshot_path) and wi_id:
            _attach_file_azure(org, project, auth, wi_id, screenshot_path)

        return {"id": wi_id, "url": wi_url}

    except urllib.error.HTTPError as e:
        return {"error": f"Azure DevOps API error {e.code}: {e.read().decode()}"}
    except Exception as e:
        return {"error": str(e)}


def _attach_file_azure(org: str, project: str, auth: str, wi_id: int, filepath: str):
    """Sube un attachment y lo vincula al work item."""
    filename = os.path.basename(filepath)

    # 1. Subir el archivo
    upload_url = (
        f"https://dev.azure.com/{org}/{project}/_apis/wit/attachments"
        f"?fileName={filename}&api-version=7.0"
    )
    with open(filepath, "rb") as f:
        file_data = f.read()

    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/octet-stream",
    }
    req = urllib.request.Request(upload_url, data=file_data, headers=headers, method="POST")
    with urllib.request.urlopen(req) as resp:
        upload_result = json.loads(resp.read().decode())

    attachment_url = upload_result.get("url", "")

    # 2. Vincular al work item
    patch_url = f"https://dev.azure.com/{org}/{project}/_apis/wit/workitems/{wi_id}?api-version=7.0"
    patch_payload = [
        {
            "op": "add",
            "path": "/relations/-",
            "value": {
                "rel": "AttachedFile",
                "url": attachment_url,
                "attributes": {"comment": "Screenshot del bug"},
            },
        }
    ]
    headers["Content-Type"] = "application/json-patch+json"
    req = urllib.request.Request(
        patch_url, data=json.dumps(patch_payload).encode(), headers=headers, method="PATCH"
    )
    urllib.request.urlopen(req)
