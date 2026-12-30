"""Optional Word-to-PDF conversion using the locally installed LibreOffice."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def word_to_pdf(content: bytes) -> bytes:
    executable = shutil.which("libreoffice") or shutil.which("soffice")
    if not executable:
        raise ValueError("Instale LibreOffice y añádalo a PATH para exportar PDF.")
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        source = folder / "documento.docx"
        source.write_bytes(content)
        profile = (folder / "profile").as_uri()
        try:
            result = subprocess.run(
                [executable, "-env:UserInstallation=" + profile, "--headless", "--convert-to",
                 "pdf", "--outdir", str(folder), str(source)],
                capture_output=True, timeout=90, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise ValueError("La conversión a PDF excedió el tiempo disponible.") from exc
        target = folder / "documento.pdf"
        if result.returncode or not target.exists():
            raise ValueError("No fue posible convertir el documento a PDF.")
        return target.read_bytes()
