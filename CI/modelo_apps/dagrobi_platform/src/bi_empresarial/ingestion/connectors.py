"""Conectores seguros de ingesta: CSV, XLSX (sin macros) y SQL solo lectura."""

from __future__ import annotations

import csv
import io
import re
from typing import Any
from urllib.parse import urlparse

import openpyxl

from src.bi_empresarial.domain.canonical import build_template_columns, build_template_example_row
from src.bi_empresarial.domain.ports import DomainKind, TabularDataset
from src.bi_empresarial.ingestion.security import (
    MAX_COLS,
    MAX_ROWS,
    IngestionSecurityError,
    inspect_xlsx_container,
    sanitize_cell_value,
    sanitize_column_name,
    validate_safe_readonly_sql,
    validate_upload_metadata,
)

_ALLOWED_SQL_SCHEMES = frozenset({"postgresql", "postgresql+psycopg", "mysql", "mysql+pymysql"})
_SAFE_TABLE_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)?$")


def _dedup_headers(raw_headers: list[Any]) -> tuple[str, ...]:
    if len(raw_headers) > MAX_COLS:
        raise IngestionSecurityError(
            f"El archivo supera el máximo permitido de {MAX_COLS} columnas."
        )
    seen: dict[str, int] = {}
    cleaned: list[str] = []
    for idx, raw in enumerate(raw_headers):
        base = sanitize_column_name(raw, idx)
        count = seen.get(base, 0)
        seen[base] = count + 1
        cleaned.append(base if count == 0 else f"{base}_{count + 1}")
    return tuple(cleaned)


def _decode_csv_bytes(payload: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return payload.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise IngestionSecurityError("No se pudo decodificar el archivo CSV con UTF-8 o Latin-1.")


def _sniff_delimiter(sample: str) -> str:
    try:
        dialect = csv.Sniffer().sniff(sample[:4096], delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","


class CsvXlsxConnector:
    """Conector seguro de archivos CSV y XLSX sin ejecución de macros ni fórmulas."""

    def read_csv_bytes(self, payload: bytes, *, filename: str = "archivo.csv") -> TabularDataset:
        """Lee y sanitiza un archivo CSV desde bytes en memoria."""
        ext = validate_upload_metadata(filename, len(payload))
        if ext != ".csv":
            raise IngestionSecurityError("Se esperaba un archivo .csv.")

        text = _decode_csv_bytes(payload)
        delimiter = _sniff_delimiter(text)
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)

        try:
            header_row = next(reader)
        except StopIteration as error:
            raise IngestionSecurityError("El archivo CSV no contiene encabezados.") from error

        columns = _dedup_headers(header_row)
        rows: list[dict[str, Any]] = []
        formula_count = 0
        truncated = False
        warnings: list[str] = []

        for row_idx, raw_row in enumerate(reader):
            if row_idx >= MAX_ROWS:
                truncated = True
                warnings.append(f"Archivo truncado al límite de {MAX_ROWS} filas.")
                break
            if not any(str(cell or "").strip() for cell in raw_row):
                continue
            record: dict[str, Any] = {}
            for col_idx, col_name in enumerate(columns):
                raw_val = raw_row[col_idx] if col_idx < len(raw_row) else None
                clean_val, is_formula = sanitize_cell_value(raw_val)
                if is_formula:
                    formula_count += 1
                record[col_name] = clean_val
            rows.append(record)

        if formula_count > 0:
            warnings.append(
                f"Se detectaron y neutralizaron {formula_count} celdas con prefijo de fórmula."
            )
        return TabularDataset(
            columns=columns,
            rows=rows,
            source_name=filename,
            source_format="csv",
            formula_cells_flagged=formula_count,
            truncated=truncated,
            warnings=tuple(warnings),
        )

    def read_xlsx_bytes(
        self,
        payload: bytes,
        *,
        filename: str = "archivo.xlsx",
        sheet_name: str | None = None,
    ) -> TabularDataset:
        """Lee un archivo .xlsx en modo read_only/data_only tras inspeccionar el contenedor ZIP."""
        ext = validate_upload_metadata(filename, len(payload))
        if ext != ".xlsx":
            raise IngestionSecurityError("Se esperaba un archivo .xlsx.")
        inspect_xlsx_container(payload)

        workbook = openpyxl.load_workbook(
            io.BytesIO(payload),
            read_only=True,
            data_only=True,
        )
        try:
            if not workbook.sheetnames:
                raise IngestionSecurityError("El libro .xlsx no contiene hojas.")
            target_sheet = sheet_name or workbook.sheetnames[0]
            if target_sheet not in workbook.sheetnames:
                raise IngestionSecurityError(f"La hoja '{target_sheet}' no existe en el libro.")
            ws = workbook[target_sheet]

            row_iter = ws.iter_rows(values_only=True)
            try:
                header_row = list(next(row_iter))
            except StopIteration as error:
                raise IngestionSecurityError("La hoja seleccionada está vacía.") from error

            # Recorta columnas nulas al final del encabezado si Excel dejó formato vacío.
            while header_row and header_row[-1] is None:
                header_row.pop()
            if not header_row:
                raise IngestionSecurityError("La primera fila no contiene encabezados válidos.")

            columns = _dedup_headers(header_row)
            rows: list[dict[str, Any]] = []
            formula_count = 0
            truncated = False
            warnings: list[str] = []

            for row_idx, raw_row in enumerate(row_iter):
                if row_idx >= MAX_ROWS:
                    truncated = True
                    warnings.append(f"Hoja truncada al límite de {MAX_ROWS} filas.")
                    break
                row_values = list(raw_row[: len(columns)])
                if not any(cell is not None and str(cell).strip() != "" for cell in row_values):
                    continue
                record: dict[str, Any] = {}
                for col_idx, col_name in enumerate(columns):
                    raw_val = row_values[col_idx] if col_idx < len(row_values) else None
                    clean_val, is_formula = sanitize_cell_value(raw_val)
                    if is_formula:
                        formula_count += 1
                    record[col_name] = clean_val
                rows.append(record)
        finally:
            workbook.close()

        if formula_count > 0:
            warnings.append(
                f"Se detectaron y neutralizaron {formula_count} celdas con prefijo de fórmula."
            )
        return TabularDataset(
            columns=columns,
            rows=rows,
            source_name=filename,
            source_format="xlsx",
            formula_cells_flagged=formula_count,
            truncated=truncated,
            warnings=tuple(warnings),
        )

    def read_tabular(self, **kwargs: Any) -> TabularDataset:
        """Implementación uniforme de DataSourcePort para CSV y XLSX."""
        filename = str(kwargs.get("filename") or "archivo.csv")
        payload = kwargs.get("payload")
        if not isinstance(payload, (bytes, bytearray)):
            raise IngestionSecurityError("Se requiere el contenido binario del archivo.")
        ext = validate_upload_metadata(filename, len(payload))
        if ext == ".csv":
            return self.read_csv_bytes(bytes(payload), filename=filename)
        return self.read_xlsx_bytes(
            bytes(payload),
            filename=filename,
            sheet_name=kwargs.get("sheet_name"),
        )


def export_domain_template_csv(domain: DomainKind) -> bytes:
    """Genera plantilla CSV descargable con columnas canónicas y una fila guía estructural."""
    columns = build_template_columns(domain)
    example = build_template_example_row(domain)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(columns)
    writer.writerow([example.get(col, "") for col in columns])
    return buf.getvalue().encode("utf-8-sig")


def export_domain_template_xlsx(domain: DomainKind) -> bytes:
    """Genera plantilla XLSX descargable limpia por dominio de negocio."""
    columns = build_template_columns(domain)
    example = build_template_example_row(domain)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = domain[:31]
    ws.append(columns)
    ws.append([example.get(col, "") for col in columns])
    out = io.BytesIO()
    wb.save(out)
    wb.close()
    return out.getvalue()


class ReadOnlySqlConnector:
    """Conector SQL de solo lectura con validación de dialecto, timeout y límite de filas."""

    @staticmethod
    def validate_dsn(dsn: str) -> str:
        """Valida que la cadena de conexión use un dialecto permitido (Postgres/MySQL)."""
        cleaned = (dsn or "").strip()
        if not cleaned:
            raise IngestionSecurityError("La cadena de conexión (DSN) no puede estar vacía.")
        parsed = urlparse(cleaned)
        if parsed.scheme.lower() not in _ALLOWED_SQL_SCHEMES:
            raise IngestionSecurityError(
                "Solo se permiten conectores de solo lectura PostgreSQL o MySQL."
            )
        if not parsed.hostname:
            raise IngestionSecurityError("El DSN debe especificar un host válido.")
        return cleaned

    @staticmethod
    def build_safe_query(
        *,
        table_name: str | None = None,
        custom_sql: str | None = None,
        limit: int = MAX_ROWS,
    ) -> str:
        """Construye o valida una consulta SELECT estricta de solo lectura acotada por LIMIT."""
        bounded_limit = max(1, min(int(limit), MAX_ROWS))
        if table_name:
            clean_table = table_name.strip()
            if not _SAFE_TABLE_RE.match(clean_table):
                raise IngestionSecurityError("Nombre de tabla SQL inválido.")
            return f"SELECT * FROM {clean_table} LIMIT {bounded_limit}"
        if custom_sql:
            ok, result = validate_safe_readonly_sql(custom_sql)
            if not ok:
                raise IngestionSecurityError(result)
            if "limit " not in result.lower():
                return f"SELECT * FROM ({result}) AS bi_sub LIMIT {bounded_limit}"
            return result
        raise IngestionSecurityError("Debes indicar table_name o custom_sql de solo lectura.")

    def read_tabular(self, **kwargs: Any) -> TabularDataset:
        """Ejecuta consulta de solo lectura contra la base del cliente usando SQLAlchemy."""
        dsn = self.validate_dsn(str(kwargs.get("dsn") or ""))
        source_name = str(kwargs.get("source_name") or "sql_source")
        query = self.build_safe_query(
            table_name=kwargs.get("table_name"),
            custom_sql=kwargs.get("custom_sql"),
            limit=int(kwargs.get("limit", MAX_ROWS)),
        )
        scheme = urlparse(dsn).scheme.lower()
        source_format: str = "mysql" if scheme.startswith("mysql") else "postgres"

        try:
            from sqlalchemy import create_engine, text
        except ImportError as error:  # pragma: no cover
            raise RuntimeError("SQLAlchemy no está instalado para conexiones SQL.") from error

        engine = create_engine(dsn, pool_pre_ping=True, pool_size=1, max_overflow=0)
        try:
            with engine.connect() as conn:
                if source_format == "postgres":
                    conn.execute(text("SET TRANSACTION READ ONLY"))
                    conn.execute(text("SET LOCAL statement_timeout = '5000ms'"))
                else:
                    conn.execute(text("SET SESSION TRANSACTION READ ONLY"))
                result = conn.execute(text(query))
                raw_cols = list(result.keys())
                columns = _dedup_headers(raw_cols)
                fetched = result.fetchmany(MAX_ROWS + 1)
                truncated = len(fetched) > MAX_ROWS
                rows: list[dict[str, Any]] = []
                formula_count = 0
                for row_tuple in fetched[:MAX_ROWS]:
                    rec: dict[str, Any] = {}
                    for idx, col_name in enumerate(columns):
                        clean_val, is_formula = sanitize_cell_value(row_tuple[idx])
                        if is_formula:
                            formula_count += 1
                        rec[col_name] = clean_val
                    rows.append(rec)
        finally:
            engine.dispose()

        warnings = (
            (f"Consulta truncada a {MAX_ROWS} filas.",) if truncated else ()
        )
        return TabularDataset(
            columns=columns,
            rows=rows,
            source_name=source_name,
            source_format=source_format,  # type: ignore[arg-type]
            formula_cells_flagged=formula_count,
            truncated=truncated,
            warnings=warnings,
        )
