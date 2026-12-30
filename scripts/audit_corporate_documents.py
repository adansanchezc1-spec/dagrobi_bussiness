"""Inspect reusable document specifications for presentation and content issues."""
import argparse
import json
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "Base/docs/10-legal/editable_templates"


def inspect(path):
    spec = json.loads(path.read_text(encoding="utf-8-sig"))
    body = json.dumps(spec.get("sections", []), ensure_ascii=False)
    findings = []
    if re.search(r"54\.000\.000|\+11%|10%.*?ReteICA|11%.*?retenci", body, re.I):
        findings.append("Tratamiento tributario fijo: requiere revisión contable.")
    if re.search(r"1019606600-1", body):
        findings.append("NIT fijo en el contenido: verificar emisor jurídico.")
    if re.search(r"StatsolBI & DagroBI", body, re.I):
        findings.append("Marca conjunta fija en el contenido: adaptar a la unidad.")
    if spec.get("include_wompi") and path.stem == "carta-proyecto":
        findings.append("El Charter contiene un bloque de pago.")
    if spec.get("include_signatures", True) and not spec.get("left_signer_name"):
        findings.append("Firmante del emisor pendiente de completar.")
    return findings


def report():
    lines = ["# Inspección de plantillas documentales", "",
             "Revisión automática de especificaciones JSON. La presentación visual y la validez jurídica requieren revisión humana.", ""]
    for path in sorted(TEMPLATES.glob("*.json")):
        findings = inspect(path)
        lines.append("## " + path.stem)
        lines.extend("- " + item for item in findings or ["Sin hallazgos en las reglas automáticas."])
        lines.append("")
    lines.extend(["# Documentos Word existentes", "",
                  "Se inspeccionan propiedades declaradas e imágenes incrustadas. Una imagen puede ser un QR y no un logo.", ""])
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    for folder in ("word", "paquete-clientes"):
        for path in sorted((ROOT / "Base/docs/10-legal" / folder).glob("*.docx")):
            try:
                with zipfile.ZipFile(path) as archive:
                    xml = archive.read("word/document.xml")
                    root = ElementTree.fromstring(xml)
                    fonts = {e.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}ascii")
                             for e in root.findall(".//w:rFonts", ns)}
                    media = [n for n in archive.namelist() if n.startswith("word/media/")]
                    body = " ".join(t.text or "" for t in root.findall(".//w:t", ns))
                findings = []
                if not media:
                    findings.append("Sin imágenes incrustadas")
                if "Montserrat" not in fonts:
                    findings.append("Montserrat no declarado en el cuerpo")
                if "1019606600-1" in body:
                    findings.append("NIT fijo por verificar")
                if "charter" in path.name.lower() and re.search(r"factur|pago|wompi", body, re.I):
                    findings.append("Revisar referencias financieras")
                lines.append("- " + folder + "/" + path.name + " — " + ("; ".join(findings) or "Sin hallazgos automáticos"))
            except (OSError, ValueError, KeyError, zipfile.BadZipFile, ElementTree.ParseError):
                lines.append("- " + folder + "/" + path.name + " — No se pudo inspeccionar.")
    lines.extend(["", "Los Word históricos se conservan. Regenerar únicamente las copias de trabajo después de la revisión jurídica y visual.", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result)
