"""
Unified Legal Document Automation Engine (CLM) for StatsolBI & DagroBI.

Capabilities:
  1. --generate-all: Regenerates the entire auditable suite (18 internal docs + 13 client docs)
     with corporate logo, Wompi QR, unique ISO identifiers, and writes a SHA-256 integrity manifest.
  2. --render-template <template_id> --vars <vars.json> --out <output.docx>:
     Dynamically injects client/deal variables ({{cliente_razon_social}}, {{cliente_nit}},
     {{codigo_contable}}, {{valor_neto}}, etc.) into any JSON template in
     Base/docs/10-legal/editable_templates/ and renders a ready-to-sign Word (.docx) file
     with auto-generated unique document ID and SHA-256 hash.
  3. --list-templates: Lists all available JSON editable templates.

Usage examples:
  python scripts/legal_automation_engine.py --generate-all
  python scripts/legal_automation_engine.py --list-templates
  python scripts/legal_automation_engine.py --render-template sla-tecnico --vars deal.json --out out/SLA_Cliente.docx
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from legal_docx_engine import BrandAssets, build_docx_from_spec

ROOT = Path(__file__).resolve().parents[1]
LEGAL_DIR = ROOT / "Base" / "docs" / "10-legal"
TEMPLATES_DIR = LEGAL_DIR / "editable_templates"
MANIFEST_PATH = LEGAL_DIR / "manifest_legal_sha256.json"
COUNTER_PATH = LEGAL_DIR / "document_sequence_state.json"

ASSETS = BrandAssets(
    logo_official=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    isotipo=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    wompi_qr=ROOT / "Base" / "social_networks" / "brand_assets" / "wompi-qr-pago.png",
)

VAR_PATTERN = re.compile(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def next_sequence_id(prefix: str) -> str:
    """Generate sequential auditable document IDs (e.g., CONT-2026-0001, SLA-2026-0001)."""
    year = datetime.now(timezone.utc).year
    key = f"{prefix.upper()}-{year}"
    state: dict[str, int] = {}
    if COUNTER_PATH.exists():
        state = json.loads(COUNTER_PATH.read_text(encoding="utf-8"))
    seq = state.get(key, 0) + 1
    state[key] = seq
    COUNTER_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    return f"{key}-{seq:04d}"


def _substitute(obj: Any, variables: dict[str, str]) -> Any:
    if isinstance(obj, str):
        return VAR_PATTERN.sub(lambda m: str(variables.get(m.group(1), m.group(0))), obj)
    if isinstance(obj, list):
        return [_substitute(item, variables) for item in obj]
    if isinstance(obj, dict):
        return {k: _substitute(v, variables) for k, v in obj.items()}
    return obj


def render_template(template_id: str, variables: dict[str, str], output_path: Path, auto_id_prefix: str | None = None) -> dict[str, Any]:
    tpl_file = TEMPLATES_DIR / f"{template_id}.json"
    if not tpl_file.exists():
        raise FileNotFoundError(f"Plantilla no encontrada: {tpl_file}")

    spec = json.loads(tpl_file.read_text(encoding="utf-8"))
    vars_merged = dict(variables)
    vars_merged.setdefault("fecha_emision", datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    if auto_id_prefix:
        generated_id = next_sequence_id(auto_id_prefix)
        vars_merged.setdefault("documento_id", generated_id)
        spec["code"] = generated_id

    spec_rendered = _substitute(spec, vars_merged)
    docx_bytes = build_docx_from_spec(spec_rendered, ASSETS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(docx_bytes)
    digest = hashlib.sha256(docx_bytes).hexdigest()

    return {
        "template_id": template_id,
        "code": spec_rendered.get("code"),
        "output_path": str(output_path),
        "size_bytes": len(docx_bytes),
        "sha256": digest,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def generate_all_suites() -> dict[str, Any]:
    import generate_client_docs
    import generate_legal_docs

    print("=== Generando Suite Legal Interna / Auditable (18 documentos) ===")
    generate_legal_docs.main()
    print("\n=== Generando Paquete Final para Clientes B2B (13 documentos) ===")
    generate_client_docs.main()

    records: list[dict[str, Any]] = []
    for folder_name in ("word", "paquete-clientes"):
        folder = LEGAL_DIR / folder_name
        if not folder.exists():
            continue
        for docx_file in sorted(folder.glob("*.docx")):
            if "StatsFirmCo" in docx_file.name:
                continue
            records.append(
                {
                    "folder": folder_name,
                    "filename": docx_file.name,
                    "size_bytes": docx_file.stat().st_size,
                    "sha256": sha256_file(docx_file),
                }
            )

    manifest = {
        "organization": "StatsolBI & DagroBI",
        "nit": "1019606600-1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_documents": len(records),
        "documents": records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] Manifiesto criptográfico SHA-256 actualizado: {MANIFEST_PATH} ({len(records)} documentos)")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor de Automatización Legal StatsolBI & DagroBI")
    parser.add_argument("--generate-all", action="store_true", help="Regenera los 31 documentos Word y el manifiesto SHA-256")
    parser.add_argument("--list-templates", action="store_true", help="Lista las plantillas JSON editables disponibles")
    parser.add_argument("--render-template", type=str, help="ID de la plantilla JSON a renderizar")
    parser.add_argument("--vars", type=str, help="Ruta a archivo JSON con variables de negocio")
    parser.add_argument("--out", type=str, help="Ruta de salida para el archivo .docx generado")
    parser.add_argument("--auto-id", type=str, default=None, help="Prefijo de consecutivo automático (ej. CONT, SLA, COT)")
    args = parser.parse_args()

    if args.list_templates:
        for p in sorted(TEMPLATES_DIR.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            print(f"- {p.stem:28s} | {data.get('code', ''):18s} | {data.get('title', '')}")
        return

    if args.generate_all:
        generate_all_suites()
        return

    if args.render_template:
        if not args.out:
            raise SystemExit("Debes especificar --out <archivo.docx>")
        variables = json.loads(Path(args.vars).read_text(encoding="utf-8")) if args.vars else {}
        result = render_template(args.render_template, variables, Path(args.out), auto_id_prefix=args.auto_id)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
