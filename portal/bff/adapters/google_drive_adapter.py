"""Google Drive API v3 Adapter & Local Hierarchical Mirror for Corporate Expedientes.

Hexagonal Architecture (Port & Adapter) supporting:
  1. OAuth2 Refresh Token (GOOGLE_DRIVE_CLIENT_ID / CLIENT_SECRET / REFRESH_TOKEN)
  2. Direct OAuth Bearer Token (GOOGLE_DRIVE_ACCESS_TOKEN)
  3. Service Account JSON (GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON)
  4. Cloud Run / GCE Metadata Server Default Service Account (automatic when
     GOOGLE_DRIVE_ROOT_FOLDER_ID is shared with the Cloud Run service account)
  5. Deterministic 8-folder BPMN mirror in `.corporate-data/drive_mirror/` so
     expedientes always maintain full folder hierarchy and 1-click ZIP export
     even offline or before Drive folder sharing is completed.
"""

from __future__ import annotations

import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DRIVE_SCOPE = "https://www.googleapis.com/auth/drive"
WORD_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
FOLDER_MIME = "application/vnd.google-apps.folder"

EXPEDIENTE_SUBFOLDERS: dict[str, str] = {
    "captacion": "01_Captacion_CRM",
    "remision": "02_Remision_y_Marca",
    "contratacion": "03_Contratacion_y_Habeas_Data",
    "planeacion": "04_Planeacion_y_Charter",
    "desarrollo": "05_Desarrollo_y_Sprints",
    "entrega": "06_Calidad_y_Entrega",
    "financiero": "07_Financiero_y_Facturacion",
    "operacion": "08_Operacion_y_Soporte",
    "rrhh": "09_RRHH_Intern_Hub",
}

KIND_TO_SUBFOLDER_KEY: dict[str, str] = {
    "registro_cliente": "captacion",
    "acta_reunion": "captacion",
    "ficha_estetica": "remision",
    "remision_cliente": "remision",
    "contrato_servicio": "contratacion",
    "orden_servicio": "contratacion",
    "tratamiento_datos": "contratacion",
    "project_charter": "planeacion",
    "acta_proceso": "planeacion",
    "requerimientos": "planeacion",
    "plan_desarrollo": "planeacion",
    "plan_servicio": "planeacion",
    "plan_sprint": "desarrollo",
    "control_desarrollo": "desarrollo",
    "control_servicio": "desarrollo",
    "pruebas": "entrega",
    "ficha_calidad": "entrega",
    "acta_aceptacion": "entrega",
    "prestacion_servicios": "financiero",
    "registro_factura": "financiero",
    "pg": "financiero",
    "acta_mantenimiento": "financiero",
    "acta_compromisos": "financiero",
    "sla": "operacion",
    "registro_soporte": "operacion",
    "soporte": "operacion",
    "producto": "operacion",
    "personal": "rrhh",
    "contrato_personal": "rrhh",
    "manual_funciones": "rrhh",
    "acta_inicio": "rrhh",
    "evaluacion": "rrhh",
    "trazabilidad": "rrhh",
    "acta_problemas": "rrhh",
    "asignacion": "rrhh",
}


def extract_drive_folder_id(raw_value: str) -> str:
    """Accept either a bare Drive folder ID or a full https://drive.google.com/... URL."""
    val = str(raw_value or "").strip()
    if not val:
        return ""
    m = re.search(r"/folders/([A-Za-z0-9_-]{10,})", val)
    if m:
        return m.group(1)
    m_id = re.search(r"[?&]id=([A-Za-z0-9_-]{10,})", val)
    if m_id:
        return m_id.group(1)
    return val if re.match(r"^[A-Za-z0-9_-]{10,}$", val) else ""


def _safe_slug(text: str, max_len: int = 48) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9ÁÉÍÓÚÑáéíóúñ _-]+", "", str(text or "")).strip()
    cleaned = re.sub(r"\s+", "_", cleaned)
    return (cleaned or "Expediente")[:max_len]


class GoogleDriveExpedienteAdapter:
    """Manages Google Drive folder trees and automatic document uploads for corporate cases."""

    def __init__(self, data_root: Path | None = None) -> None:
        base_root = data_root or (Path(__file__).resolve().parents[3] / ".corporate-data")
        self.data_root = Path(base_root)
        self.mirror_root = self.data_root / "drive_mirror"
        self.config_path = self.data_root / "drive_config.json"
        self.mirror_root.mkdir(parents=True, exist_ok=True)

    def _load_persisted_config(self) -> dict[str, str]:
        if not self.config_path.exists():
            return {}
        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
            return {str(k): str(v) for k, v in data.items() if isinstance(v, str)}
        except Exception:
            return {}

    def save_config(
        self,
        *,
        root_folder_id: str = "",
        client_id: str = "",
        client_secret: str = "",
        refresh_token: str = "",
        service_account_json: str = "",
        access_token: str = "",
    ) -> dict[str, Any]:
        current = self._load_persisted_config()
        clean_folder = extract_drive_folder_id(root_folder_id)
        if root_folder_id != "":
            current["root_folder_id"] = clean_folder
        if client_id.strip():
            current["client_id"] = client_id.strip()
        if client_secret.strip():
            current["client_secret"] = client_secret.strip()
        if refresh_token.strip():
            current["refresh_token"] = refresh_token.strip()
        if service_account_json.strip():
            current["service_account_json"] = service_account_json.strip()
        if access_token.strip():
            current["access_token"] = access_token.strip()

        self.data_root.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(json.dumps(current, indent=2, ensure_ascii=False), encoding="utf-8")
        return self.get_status()

    def _effective_setting(self, key: str, env_names: tuple[str, ...]) -> str:
        persisted = self._load_persisted_config()
        if persisted.get(key, "").strip():
            return persisted[key].strip()
        for env_name in env_names:
            val = os.getenv(env_name, "").strip()
            if val:
                return val
        return ""

    @property
    def root_folder_id(self) -> str:
        raw = self._effective_setting("root_folder_id", ("GOOGLE_DRIVE_ROOT_FOLDER_ID", "GDRIVE_FOLDER_ID"))
        return extract_drive_folder_id(raw)

    def _detect_metadata_service_account_email(self) -> str:
        req = urllib.request.Request(
            "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/email",
            headers={"Metadata-Flavor": "Google"},
        )
        try:
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                return resp.read().decode("utf-8").strip()
        except Exception:
            return ""

    def _resolve_token_and_mode(self) -> tuple[str, str, str]:
        """Return (access_token, auth_mode, principal_email)."""
        # 1. Explicit OAuth Access Token
        direct_token = self._effective_setting("access_token", ("GOOGLE_DRIVE_ACCESS_TOKEN",))
        if direct_token:
            return direct_token, "oauth_access_token", ""

        # 2. OAuth2 Refresh Token
        cid = self._effective_setting("client_id", ("GOOGLE_DRIVE_CLIENT_ID",))
        csec = self._effective_setting("client_secret", ("GOOGLE_DRIVE_CLIENT_SECRET",))
        rtok = self._effective_setting("refresh_token", ("GOOGLE_DRIVE_REFRESH_TOKEN",))
        if cid and csec and rtok:
            body = urllib.parse.urlencode({
                "client_id": cid,
                "client_secret": csec,
                "refresh_token": rtok,
                "grant_type": "refresh_token",
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://oauth2.googleapis.com/token",
                data=body,
                method="POST",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                tok_data = json.loads(resp.read().decode("utf-8"))
            return str(tok_data.get("access_token", "")), "oauth_refresh_token", ""

        # 3. Service Account JSON (inline string or file path)
        sa_raw = self._effective_setting(
            "service_account_json",
            ("GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON", "GOOGLE_APPLICATION_CREDENTIALS"),
        )
        if sa_raw:
            from google.auth.transport.requests import Request as GoogleAuthRequest
            from google.oauth2 import service_account

            if sa_raw.lstrip().startswith("{"):
                info = json.loads(sa_raw)
                creds = service_account.Credentials.from_service_account_info(info, scopes=[DRIVE_SCOPE])
            elif Path(sa_raw).is_file():
                creds = service_account.Credentials.from_service_account_file(sa_raw, scopes=[DRIVE_SCOPE])
            else:
                creds = None
            if creds is not None:
                creds.refresh(GoogleAuthRequest())
                return str(creds.token or ""), "service_account_json", str(getattr(creds, "service_account_email", ""))

        # 4. Cloud Run GCE Metadata Server (active when root_folder_id is configured!)
        if self.root_folder_id:
            sa_email = self._detect_metadata_service_account_email()
            if sa_email:
                meta_url = (
                    "http://metadata.google.internal/computeMetadata/v1/instance/"
                    f"service-accounts/default/token?scopes={urllib.parse.quote(DRIVE_SCOPE, safe='')}"
                )
                req = urllib.request.Request(meta_url, headers={"Metadata-Flavor": "Google"})
                try:
                    with urllib.request.urlopen(req, timeout=3) as resp:
                        tok_data = json.loads(resp.read().decode("utf-8"))
                    tok = str(tok_data.get("access_token", ""))
                    if tok:
                        return tok, "cloud_run_service_account", sa_email
                except Exception:
                    pass

        return "", "local_mirror", self._detect_metadata_service_account_email()

    def get_status(self) -> dict[str, Any]:
        folder_id = self.root_folder_id
        sa_email = self._detect_metadata_service_account_email()
        try:
            token, mode, principal = self._resolve_token_and_mode()
            connected = bool(token and folder_id)
        except Exception as err:
            token, mode, principal, connected = "", f"error: {err}", sa_email, False

        return {
            "connected": connected,
            "mode": mode if connected else ("folder_pending" if token and not folder_id else mode),
            "root_folder_id": folder_id,
            "root_folder_url": f"https://drive.google.com/drive/folders/{folder_id}" if folder_id else "",
            "service_account_email": principal or sa_email,
            "mirror_dir": str(self.mirror_root),
            "subfolders_standard": list(EXPEDIENTE_SUBFOLDERS.values()),
        }

    # -------------------- LOW-LEVEL GOOGLE DRIVE REST API v3 --------------------
    def _drive_json_request(
        self,
        token: str,
        method: str,
        url: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Authorization": f"Bearer {token}"}
        if data is not None:
            headers["Content-Type"] = "application/json; charset=UTF-8"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def _find_child_in_drive(self, token: str, parent_id: str, name: str, mime_type: str = "") -> dict[str, Any] | None:
        escaped_name = name.replace("\\", "\\\\").replace("'", "\\'")
        q_parts = [f"'{parent_id}' in parents", f"name = '{escaped_name}'", "trashed = false"]
        if mime_type:
            q_parts.append(f"mimeType = '{mime_type}'")
        q = urllib.parse.quote(" and ".join(q_parts))
        url = (
            f"https://www.googleapis.com/drive/v3/files?q={q}"
            "&fields=files(id,name,webViewLink)&pageSize=1"
            "&supportsAllDrives=true&includeItemsFromAllDrives=true"
        )
        res = self._drive_json_request(token, "GET", url)
        files = res.get("files") or []
        return files[0] if files else None

    def _ensure_drive_folder(self, token: str, parent_id: str, folder_name: str) -> dict[str, str]:
        existing = self._find_child_in_drive(token, parent_id, folder_name, FOLDER_MIME)
        if existing:
            fid = existing["id"]
            return {
                "id": fid,
                "url": existing.get("webViewLink") or f"https://drive.google.com/drive/folders/{fid}",
            }
        url = "https://www.googleapis.com/drive/v3/files?fields=id,name,webViewLink&supportsAllDrives=true"
        created = self._drive_json_request(
            token,
            "POST",
            url,
            payload={
                "name": folder_name,
                "mimeType": FOLDER_MIME,
                "parents": [parent_id],
            },
        )
        fid = created["id"]
        return {
            "id": fid,
            "url": created.get("webViewLink") or f"https://drive.google.com/drive/folders/{fid}",
        }

    def _upload_or_update_drive_file(
        self,
        token: str,
        parent_id: str,
        filename: str,
        content: bytes,
        mime_type: str = WORD_MIME,
    ) -> dict[str, str]:
        existing = self._find_child_in_drive(token, parent_id, filename)
        boundary = "===StatsFirmCoDriveBoundary2026==="
        meta: dict[str, Any] = {"name": filename}
        if not existing:
            meta["parents"] = [parent_id]

        multipart_body = (
            f"--{boundary}\r\n"
            "Content-Type: application/json; charset=UTF-8\r\n\r\n"
            f"{json.dumps(meta)}\r\n"
            f"--{boundary}\r\n"
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")

        if existing:
            fid = existing["id"]
            url = (
                f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
                "?uploadType=multipart&fields=id,name,webViewLink&supportsAllDrives=true"
            )
            method = "PATCH"
        else:
            url = (
                "https://www.googleapis.com/upload/drive/v3/files"
                "?uploadType=multipart&fields=id,name,webViewLink&supportsAllDrives=true"
            )
            method = "POST"

        req = urllib.request.Request(
            url,
            data=multipart_body,
            method=method,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": f"multipart/related; boundary={boundary}",
            },
        )
        with urllib.request.urlopen(req, timeout=35) as resp:
            uploaded = json.loads(resp.read().decode("utf-8"))
        fid = uploaded["id"]
        return {
            "id": fid,
            "url": uploaded.get("webViewLink") or f"https://drive.google.com/file/d/{fid}/view",
        }

    # -------------------- HIGH-LEVEL EXPEDIENTE FOLDER & DOCUMENT SYNC --------------------
    def case_folder_title(self, case_id: str, client: str, units: str, service_type: str) -> str:
        short = str(case_id)[:8].upper()
        return f"[EXP-{short}] {client.strip()} — {units.strip()} ({service_type.strip()})"

    def _ensure_local_mirror_folders(self, case_id: str, client: str) -> Path:
        short = str(case_id)[:8].upper()
        case_dir = self.mirror_root / f"EXP-{short}_{_safe_slug(client)}"
        case_dir.mkdir(parents=True, exist_ok=True)
        for sub_name in EXPEDIENTE_SUBFOLDERS.values():
            (case_dir / sub_name).mkdir(parents=True, exist_ok=True)
        return case_dir

    def provision_case_workspace(
        self,
        *,
        case_id: str,
        client: str,
        units: str,
        service_type: str,
    ) -> dict[str, Any]:
        """Create the standardized 9-subfolder BPMN workspace in local mirror + Google Drive (if connected)."""
        mirror_dir = self._ensure_local_mirror_folders(case_id, client)
        folder_title = self.case_folder_title(case_id, client, units, service_type)
        result: dict[str, Any] = {
            "drive_synced": False,
            "drive_mode": "local_mirror",
            "drive_folder_id": "",
            "drive_folder_url": "",
            "drive_subfolders": {},
            "mirror_path": str(mirror_dir),
            "folder_title": folder_title,
            "last_drive_sync": datetime.now(timezone.utc).isoformat(),
        }
        root_id = self.root_folder_id
        if not root_id:
            return result
        try:
            token, mode, _ = self._resolve_token_and_mode()
            if not token:
                return result
            main_folder = self._ensure_drive_folder(token, root_id, folder_title)
            sub_map: dict[str, dict[str, str]] = {}
            for key, sub_name in EXPEDIENTE_SUBFOLDERS.items():
                sub_map[key] = self._ensure_drive_folder(token, main_folder["id"], sub_name)
            result.update({
                "drive_synced": True,
                "drive_mode": mode,
                "drive_folder_id": main_folder["id"],
                "drive_folder_url": main_folder["url"],
                "drive_subfolders": sub_map,
            })
        except Exception as err:
            result["drive_error"] = str(err)[:300]
        return result

    def sync_case_document(
        self,
        *,
        case_data: dict[str, Any],
        kind: str,
        filename: str,
        content: bytes,
    ) -> dict[str, Any]:
        """Save document into its BPMN subfolder in the local mirror and upload/update in Google Drive."""
        case_id = str(case_data.get("id") or "")
        client = str(case_data.get("client") or "Cliente")
        sub_key = KIND_TO_SUBFOLDER_KEY.get(kind, "captacion")
        sub_name = EXPEDIENTE_SUBFOLDERS[sub_key]

        mirror_dir = self._ensure_local_mirror_folders(case_id, client)
        safe_fname = Path(filename).name
        target_local = mirror_dir / sub_name / safe_fname
        target_local.write_bytes(content)

        sync_info: dict[str, Any] = {
            "subfolder_key": sub_key,
            "subfolder_name": sub_name,
            "local_path": str(target_local),
            "drive_synced": False,
            "drive_file_id": "",
            "drive_file_url": "",
        }

        root_id = self.root_folder_id
        if not root_id:
            return sync_info

        try:
            token, _, _ = self._resolve_token_and_mode()
            if not token:
                return sync_info
            subfolders = case_data.get("drive_subfolders") or {}
            parent_folder_id = ((subfolders.get(sub_key) or {}).get("id")) if isinstance(subfolders, dict) else ""
            if not parent_folder_id:
                prov = self.provision_case_workspace(
                    case_id=case_id,
                    client=client,
                    units=str(case_data.get("units") or "STATSOLBI"),
                    service_type=str(case_data.get("service_type") or "software"),
                )
                subfolders = prov.get("drive_subfolders") or {}
                parent_folder_id = (subfolders.get(sub_key) or {}).get("id", "")
                sync_info["provisioned_workspace"] = prov
            if parent_folder_id:
                mime = WORD_MIME if safe_fname.lower().endswith(".docx") else "application/octet-stream"
                up = self._upload_or_update_drive_file(token, parent_folder_id, safe_fname, content, mime)
                sync_info.update({
                    "drive_synced": True,
                    "drive_file_id": up["id"],
                    "drive_file_url": up["url"],
                })
        except Exception as err:
            sync_info["drive_error"] = str(err)[:300]
        return sync_info

    def build_case_drive_zip(self, case_data: dict[str, Any], documents_with_bytes: list[tuple[dict[str, Any], bytes]]) -> tuple[str, bytes]:
        """Export the complete 9-subfolder Google Drive BPMN expediente tree as a ready-to-archive .zip."""
        case_id = str(case_data.get("id") or "")[:8].upper()
        client = str(case_data.get("client") or "Cliente")
        root_name = f"EXP-{case_id}_{_safe_slug(client)}"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for sub_name in EXPEDIENTE_SUBFOLDERS.values():
                zf.writestr(f"{root_name}/{sub_name}/.keep", "")
            for doc_meta, raw in documents_with_bytes:
                sub_key = KIND_TO_SUBFOLDER_KEY.get(str(doc_meta.get("kind") or ""), "captacion")
                sub_name = EXPEDIENTE_SUBFOLDERS[sub_key]
                fname = Path(str(doc_meta.get("name") or "documento.docx")).name
                zf.writestr(f"{root_name}/{sub_name}/{fname}", raw)
            summary = {
                "expediente_id": case_data.get("id"),
                "cliente": client,
                "terceros": case_data.get("third_party"),
                "unidad": case_data.get("units"),
                "servicio": case_data.get("service_type"),
                "fase_bpmn_actual": case_data.get("phase"),
                "valor_contractual_cop": case_data.get("contract_value"),
                "crm_reference": case_data.get("crm_reference"),
                "jira_reference": case_data.get("jira_reference"),
                "drive_folder_url": case_data.get("drive_folder_url", ""),
                "total_documentos": len(documents_with_bytes),
                "exported_at_utc": datetime.now(timezone.utc).isoformat(),
            }
            zf.writestr(f"{root_name}/00_INDICE_EXPEDIENTE_BPMN.json", json.dumps(summary, indent=2, ensure_ascii=False))
        return f"{root_name}_Drive_BPMN.zip", buf.getvalue()
