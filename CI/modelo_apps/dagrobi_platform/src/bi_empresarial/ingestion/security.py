"""Controles de seguridad para entradas no confiables (Reglas 5 y 6 de DagroBI)."""

from __future__ import annotations

import hashlib
import hmac
import io
import os
import re
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

DEFAULT_MAX_UPLOAD_MB = 10
HARD_MAX_UPLOAD_MB = 25
MAX_ROWS = 100_000
MAX_COLS = 120
MAX_CELL_CHARS = 500
MAX_XLSX_SHEETS = 15
MAX_XLSX_UNCOMPRESSED_BYTES = 60 * 1024 * 1024
MAX_ZIP_COMPRESSION_RATIO = 100.0
ALLOWED_UPLOAD_EXTENSIONS = frozenset({".csv", ".xlsx"})
BLOCKED_MACRO_EXTENSIONS = frozenset({".xlsm", ".xlsb", ".xltm", ".xlam", ".xls"})

_FORMULA_PREFIXES = ("=", "@", "\t", "\r")
_PROMPT_INJECTION_RE = re.compile(
    r"(ignore\s+(all\s+)?previous|system\s*:|assistant\s*:|<\|.*?\|>|```|</?[a-z]+>)",
    re.IGNORECASE,
)
_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE|"
    r"MERGE|CALL|EXEC|COPY|ATTACH|DETACH|PRAGMA)\b",
    re.IGNORECASE,
)
_FORBIDDEN_SCHEMA_PATTERN = re.compile(
    r"\b(identity|finance|bi|pg_catalog|information_schema|sqlite_master)\b",
    re.IGNORECASE,
)


def validate_safe_readonly_sql(sql: str) -> tuple[bool, str]:
    """Valida que una consulta SQL sea estrictamente SELECT de lectura sin múltiples sentencias."""
    cleaned = (sql or "").strip()
    if not cleaned:
        return False, "La consulta SQL está vacía."
    if ";" in cleaned.rstrip(";"):
        return False, "No se permiten múltiples sentencias SQL separadas por punto y coma."
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        return False, "No se permiten comentarios SQL embebidos por seguridad."
    if not cleaned.upper().startswith(("SELECT ", "WITH ")):
        return False, "Solo se permiten sentencias SELECT de lectura."
    if _FORBIDDEN_SQL_PATTERN.search(cleaned):
        return False, "La consulta contiene operaciones de escritura no permitidas."
    if _FORBIDDEN_SCHEMA_PATTERN.search(cleaned):
        return False, "Acceso restringido: no se permite consultar esquemas internos."
    return True, cleaned.rstrip(";")


class IngestionSecurityError(ValueError):
    """Error lanzado ante archivos maliciosos, límites excedidos o formatos peligrosos."""


def max_upload_bytes() -> int:
    """Retorna el tope de bytes permitido por archivo subido (máximo absoluto 25 MB)."""
    raw = os.getenv("BI_MAX_UPLOAD_MB", str(DEFAULT_MAX_UPLOAD_MB)).strip()
    try:
        mb = int(raw)
    except ValueError:
        mb = DEFAULT_MAX_UPLOAD_MB
    clamped_mb = max(1, min(mb, HARD_MAX_UPLOAD_MB))
    return clamped_mb * 1024 * 1024


def validate_upload_metadata(filename: str, size_bytes: int) -> str:
    """Valida extensión segura, ausencia de traversal y tamaño máximo del archivo."""
    clean_name = (filename or "").strip()
    if not clean_name or ".." in clean_name or "/" in clean_name or "\\" in clean_name:
        raise IngestionSecurityError("Nombre de archivo inválido.")
    ext = Path(clean_name).suffix.lower()
    if ext in BLOCKED_MACRO_EXTENSIONS:
        raise IngestionSecurityError(
            f"Extensión '{ext}' bloqueada por seguridad (soporte potencial de macros)."
        )
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise IngestionSecurityError(
            f"Formato '{ext or 'desconocido'}' no soportado. Usa .csv o .xlsx."
        )
    if size_bytes <= 0:
        raise IngestionSecurityError("El archivo está vacío.")
    limit = max_upload_bytes()
    if size_bytes > limit:
        raise IngestionSecurityError(
            f"El archivo excede el límite permitido ({limit // (1024 * 1024)} MB)."
        )
    return ext


def inspect_xlsx_container(payload: bytes) -> None:
    """Inspecciona el ZIP de un .xlsx antes de abrirlo para bloquear macros y zip-bombs."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(payload))
    except zipfile.BadZipFile as error:
        raise IngestionSecurityError("Archivo .xlsx corrupto o inválido.") from error

    with zf:
        infos = zf.infolist()
        if len(infos) > 500:
            raise IngestionSecurityError("El archivo .xlsx contiene demasiadas entradas internas.")
        total_uncompressed = 0
        sheet_count = 0
        for info in infos:
            lower_name = info.filename.lower()
            if "vbaproject.bin" in lower_name or lower_name.endswith(".bin"):
                raise IngestionSecurityError(
                    "Archivo .xlsx rechazado: contiene binarios o macros embebidas."
                )
            if lower_name.startswith("xl/worksheets/sheet") and lower_name.endswith(".xml"):
                sheet_count += 1
            if info.file_size > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise IngestionSecurityError(
                    "Archivo .xlsx rechazado: entrada interna excede el tamaño seguro."
                )
            total_uncompressed += info.file_size
            if total_uncompressed > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise IngestionSecurityError(
                    "Archivo .xlsx rechazado por exceder el tamaño descomprimido máximo."
                )
            if info.compress_size > 0 and info.file_size > 10_240:
                ratio = info.file_size / info.compress_size
                if ratio > MAX_ZIP_COMPRESSION_RATIO:
                    raise IngestionSecurityError(
                        "Archivo .xlsx rechazado por relación de compresión anómala (zip-bomb)."
                    )
        if sheet_count > MAX_XLSX_SHEETS:
            raise IngestionSecurityError(
                f"El libro supera el máximo de {MAX_XLSX_SHEETS} hojas permitidas."
            )


def _is_finite_number_text(text: str) -> bool:
    try:
        val = Decimal(text.replace(",", ""))
        return val.is_finite()
    except (InvalidOperation, ValueError):
        return False


def is_formula_payload(raw_text: str) -> bool:
    """Detecta expresiones de fórmula o inyección CSV (=, @, +, - no numéricos, tab/cr)."""
    if not raw_text:
        return False
    if raw_text[0] in _FORMULA_PREFIXES:
        return True
    if raw_text[0] in ("+", "-") and not _is_finite_number_text(raw_text):
        return True
    return False


def sanitize_cell_value(value: Any, *, max_chars: int = MAX_CELL_CHARS) -> tuple[str | None, bool]:
    """Convierte celda a texto seguro sin caracteres de control ni fórmulas ejecutables."""
    if value is None:
        return None, False
    text = _CONTROL_CHARS_RE.sub("", str(value)).strip()
    if not text:
        return None, False
    if len(text) > max_chars:
        text = text[:max_chars]
    if is_formula_payload(text):
        # Prefijo comilla simple neutraliza ejecución en hojas de cálculo y preserva auditoría.
        return f"'{text}", True
    return text, False


def sanitize_column_name(raw_name: Any, index: int) -> str:
    """Normaliza encabezados de columna eliminando caracteres de control y exceso de longitud."""
    cleaned = _CONTROL_CHARS_RE.sub(" ", str(raw_name or "")).replace("\n", " ").replace("\r", " ")
    cleaned = " ".join(cleaned.split())
    if not cleaned:
        return f"col_{index + 1}"
    return cleaned[:120]


def sanitize_prompt_text(raw_text: Any, *, max_len: int = 80) -> str:
    """Sanitiza texto aportado por el cliente antes de incluirlo en prompts hacia LLM."""
    text = _CONTROL_CHARS_RE.sub(" ", str(raw_text or ""))
    text = text.replace("\n", " ").replace("\r", " ")
    text = _PROMPT_INJECTION_RE.sub(" ", text)
    text = " ".join(text.split())
    return text[:max_len]


def hmac_key_from_env() -> bytes:
    """Obtiene llave HMAC para seudonimización PII sin secretos embebidos en código."""
    raw = os.getenv("BI_PII_HMAC_KEY", "").strip() or os.getenv("JWT_SECRET_KEY", "").strip()
    if len(raw.encode("utf-8")) < 32 or raw.startswith("replace-with-"):
        raise RuntimeError(
            "Configura BI_PII_HMAC_KEY (o JWT_SECRET_KEY >= 32 bytes) para seudonimizar PII."
        )
    return raw.encode("utf-8")


def pseudonymize_identifier(
    tenant_id: int,
    raw_value: Any,
    *,
    secret_key: bytes | None = None,
) -> str | None:
    """Seudonimiza identificadores PII (p. ej. cédula/empleado_id) con HMAC por tenant."""
    if raw_value is None:
        return None
    text = str(raw_value).strip()
    if not text:
        return None
    key = secret_key if secret_key is not None else hmac_key_from_env()
    msg = f"t{tenant_id}:{text}".encode()
    digest = hmac.new(key, msg, hashlib.sha256).hexdigest()[:24]
    return f"pse_{digest}"
