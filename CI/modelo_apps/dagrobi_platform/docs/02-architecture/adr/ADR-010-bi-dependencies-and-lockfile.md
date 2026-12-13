# ADR-010: Gestión de Dependencias, Extras por Servicio, Generación PDF y Lockfile

- **Fecha**: 2026-12-11
- **Estado**: Aceptado
- **Fase PDCO**: `PLAN → DEVELOPMENT`
- **Estándares**: SWEBOK, PEP 508 / PEP 621, FinOps (tamaño de imágenes)

---

## 1. Contexto

El módulo «BI Empresarial» exige librerías adicionales no declaradas actualmente en `pyproject.toml` (`streamlit`, `gradio`, `plotly`, `matplotlib`, `seaborn`) y soporte para lectura de Excel, catálogos YAML, parches declarativos y generación de reportes PDF/HTML. Al mismo tiempo, la auditoría detectó deriva entre `pyproject.toml` y `requirements.txt`, ausencia de techo de versión en `google-genai` y ausencia de un lockfile reproducible.

## 2. Decisión

1. **Separación de *extras* en `pyproject.toml`** (mantiene liviana la imagen `api` y evita arrastrar Gradio/Streamlit al backend):
   - **`bi-core`** (requerido por el motor BI en `api`): `plotly>=5.24,<7`, `matplotlib>=3.9,<4`, `seaborn>=0.13,<1`, `openpyxl>=3.1,<4` (lectura en modo `read_only` de libros `.xlsx`/`.xlsm` aportados por clientes), `PyYAML>=6.0,<7` (catálogo versionado de KPIs en `src/bi_empresarial/catalog/*.yaml`).
   - **`bi-studio`**: `gradio>=5,<6`, `httpx>=0.27,<1`.
   - **`bi-dash`**: `streamlit>=1.40,<2`, `plotly>=5.24,<7`, `httpx>=0.27,<1`.
   - **`python-dotenv>=1.0,<2`** y **`google-genai>=2.22,<3`** quedan explícitos y acotados en `dependencies`.

2. **Generación de PDF sin WeasyPrint**:
   - Se descarta `WeasyPrint` porque exige bibliotecas nativas del sistema (`cairo`, `pango`, `gdk-pixbuf`) que duplican el tamaño de la imagen Docker y complican los builds en Windows/Cloud Run.
   - Los reportes PDF se generarán con **`matplotlib.backends.backend_pdf.PdfPages`** (ya incluido en el stack obligatorio junto con Seaborn), y los reportes HTML con plantillas declarativas estáticas/seguras (escape HTML estándar, evaluando Jinja2 con ADR aparte solo si la complejidad lo justifica en Fase 5).

3. **Parches de `DashboardSpec` sin librería externa**:
   - El subconjunto estricto de RFC 6902 (`add`, `replace`, `remove` sobre rutas en lista blanca) se implementará en `bi_empresarial.domain` en Python puro (~80 líneas), evitando una dependencia externa adicional.

4. **Línea base de calidad (`ruff` y cobertura)** y **Lockfile**:
   - `pyproject.toml` mantiene `ruff` estricto (`E, F, I, UP, B`) sobre `src/bi_empresarial/**` y pruebas nuevas, con `per-file-ignores` documentado para deuda histórica heredada mientras se sanea en operaciones futuras.
   - Cada actualización de dependencias debe regenerar archivos bloqueados reproducibles (`pip freeze` / `uv pip compile`) en CI antes de promover a producción.

## 3. Consecuencias

- **Positivas**: Imágenes Docker mínimas por servicio; cero dependencias nativas C extra para PDF; compatibilidad directa en Windows y Linux; trazabilidad normativa de cada librería agregada.
- **Negativas / Trade-offs**: `PdfPages` requiere diseñar explícitamente la maquetación de páginas en Matplotlib (resuelto mediante un componente reutilizable en `bi_empresarial.reporting` en la Fase 5).
