"""
Reusable Auditable Word (.docx) Document Engine for StatsolBI & DagroBI.

Applies the official StatsolBI editorial visual identity:
  - Palette (Zero Gradients): Carbón #1C1F26, Blanco #FFFFFF, Niebla #D9DBDE,
    Acero #8A919E, Pizarra #565D6B.
  - Typography: Montserrat (Bold 700 headings / Medium 500 body).
  - Clean legal/commercial layouts with strictly required Colombian legal clauses.
"""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any, Iterable, Sequence

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

# StatsolBI Official Brand Palette (Zero Gradients)
HEX_FOREST = "1C1F26"        # Carbón (Primary dark base)
HEX_EMERALD = "565D6B"       # Pizarra (Secondary dark accent)
HEX_EMERALD_SOFT = "F4F5F6"  # Light Niebla tint for subtle labels
HEX_BONE = "F6F7F8"          # Clean neutral row alternation
HEX_INK = "1C1F26"           # Carbón ink
HEX_MUTED = "565D6B"         # Pizarra supporting text
HEX_BORDER = "D9DBDE"        # Niebla crisp borders
HEX_WARN_BG = "F4F5F6"       # Neutral high-contrast notice background
HEX_WARN_BORDER = "1C1F26"   # Carbón left bar

RGB_FOREST = RGBColor(0x1C, 0x1F, 0x26)   # Carbón #1C1F26
RGB_EMERALD = RGBColor(0x56, 0x5D, 0x6B)  # Pizarra #565D6B
RGB_INK = RGBColor(0x1C, 0x1F, 0x26)      # Carbón #1C1F26
RGB_MUTED = RGBColor(0x8A, 0x91, 0x9E)    # Acero #8A919E
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)    # Blanco #FFFFFF
RGB_WARN = RGBColor(0x1C, 0x1F, 0x26)     # Carbón #1C1F26

FONT_PRIMARY = "Montserrat"


@dataclass(frozen=True)
class BrandAssets:
    """Paths to verified corporate visual assets."""

    logo_official: Path
    isotipo: Path
    wompi_qr: Path


@dataclass(frozen=True)
class DocumentMeta:
    """ISO 9001 auditable metadata for a controlled legal/tax document."""

    code: str
    title: str
    subtitle: str
    version: str
    date: str
    unit: str
    category: str
    bpmn_process: str
    standards: str
    custodian: str
    approver: str = "Dirección General (DIR)"
    classification: str = "Uso Corporativo / Auditable"
    client_facing: bool = False


def _set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=90, bottom=90, left=130, right=130) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for edge, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _set_table_borders(table, color: str = HEX_BORDER, sz: str = "4") -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _set_borderless(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def _set_row_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def _add_page_number_fields(run_container_paragraph) -> None:
    """Append 'Página X de Y' dynamic Word fields to a paragraph."""
    r1 = run_container_paragraph.add_run("Página ")
    r1.font.name = FONT_PRIMARY
    r1.font.size = Pt(8)
    r1.font.color.rgb = RGB_MUTED

    for field_name, suffix in (("PAGE", " de "), ("NUMPAGES", "")):
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = f" {field_name} "
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")

        r = run_container_paragraph.add_run()
        r.font.name = FONT_PRIMARY
        r.font.size = Pt(8)
        r.font.color.rgb = RGB_MUTED
        r._r.append(fld_begin)
        r._r.append(instr)
        r._r.append(fld_sep)
        r._r.append(fld_end)

        if suffix:
            rs = run_container_paragraph.add_run(suffix)
            rs.font.name = FONT_PRIMARY
            rs.font.size = Pt(8)
            rs.font.color.rgb = RGB_MUTED


class CorporateDocBuilder:
    """Builder for auditable Colombian legal & accounting Word documents."""

    def __init__(self, meta: DocumentMeta, assets: BrandAssets) -> None:
        self.meta = meta
        self.assets = assets
        self.doc = Document()
        self._configure_page()
        self._configure_styles()
        self._configure_header_footer()
        self._add_cover_banner()

    def _configure_page(self) -> None:
        section = self.doc.sections[0]
        section.page_width = Cm(21.59)   # Letter (Colombia standard)
        section.page_height = Cm(27.94)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)
        section.header_distance = Cm(0.9)
        section.footer_distance = Cm(0.9)
        section.different_first_page_header_footer = True

    def _configure_styles(self) -> None:
        normal = self.doc.styles["Normal"]
        normal.font.name = FONT_PRIMARY
        normal.font.size = Pt(10)
        normal.font.color.rgb = RGB_INK
        normal.paragraph_format.space_after = Pt(5)
        normal.paragraph_format.line_spacing = 1.15

        # Set core properties for auditability
        props = self.doc.core_properties
        props.title = self.meta.title
        props.subject = f"{self.meta.code} · {self.meta.category} · NIT 1019606600-1"
        props.author = "StatsolBI & DagroBI — Área Legal y Contable"
        props.keywords = f"StatsolBI, DagroBI, Colombia, {self.meta.code}, {self.meta.standards}"
        props.comments = f"Documento controlado versión {self.meta.version} emitido el {self.meta.date}."

    def _configure_header_footer(self) -> None:
        section = self.doc.sections[0]

        # Running Header (pages 2+)
        header = section.header
        hp = header.paragraphs[0]
        hp.paragraph_format.space_after = Pt(2)
        htbl = header.add_table(rows=1, cols=3, width=Cm(17.19))
        htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(htbl, color=HEX_BORDER, sz="4")
        c0, c1, c2 = htbl.rows[0].cells
        c0.width = Cm(2.0)
        c1.width = Cm(11.39)
        c2.width = Cm(3.8)
        for c in (c0, c1, c2):
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_margins(c, top=45, bottom=45, left=80, right=80)

        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_after = Pt(0)
        if self.assets.isotipo.exists():
            p0.add_run().add_picture(str(self.assets.isotipo), width=Cm(1.05))

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r_title = p1.add_run(f"{self.meta.title}\n")
        r_title.bold = True
        r_title.font.name = FONT_PRIMARY
        r_title.font.size = Pt(8.5)
        r_title.font.color.rgb = RGB_FOREST
        r_sub = p1.add_run("StatsolBI & DagroBI · NIT 1019606600-1 · Bogotá D.C., Colombia")
        r_sub.font.name = FONT_PRIMARY
        r_sub.font.size = Pt(7.5)
        r_sub.font.color.rgb = RGB_MUTED

        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.space_after = Pt(0)
        r_code = p2.add_run(f"Código: {self.meta.code}\n")
        r_code.bold = True
        r_code.font.name = FONT_PRIMARY
        r_code.font.size = Pt(8)
        r_code.font.color.rgb = RGB_EMERALD
        r_ver = p2.add_run(f"Versión: {self.meta.version} · {self.meta.date}")
        r_ver.font.name = FONT_PRIMARY
        r_ver.font.size = Pt(7.5)
        r_ver.font.color.rgb = RGB_MUTED

        # Running Footer (both first page and subsequent pages)
        footer_text = (
            "StatsolBI & DagroBI · Datos, BI y software que resuelven · NIT 1019606600-1 · contacto@dagrobi.com   |   "
            if self.meta.client_facing
            else "StatsolBI & DagroBI · NIT 1019606600-1 · Documento Controlado   |   "
        )
        for footer in (section.first_page_footer, section.footer):
            fp = footer.paragraphs[0]
            fp.paragraph_format.space_before = Pt(2)
            fp.paragraph_format.space_after = Pt(0)
            p_pr = fp._p.get_or_add_pPr()
            p_bdr = parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="4" w:space="4" w:color="{HEX_BORDER}"/>'
                f"</w:pBdr>"
            )
            p_pr.append(p_bdr)
            r_left = fp.add_run(footer_text)
            r_left.font.name = FONT_PRIMARY
            r_left.font.size = Pt(8)
            r_left.font.color.rgb = RGB_MUTED
            _add_page_number_fields(fp)

    def _add_cover_banner(self) -> None:
        """Add institutional top banner with official logo + ISO document control grid."""
        banner = self.doc.add_table(rows=1, cols=2)
        banner.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_borderless(banner)
        c_logo, c_info = banner.rows[0].cells
        c_logo.width = Cm(3.4)
        c_info.width = Cm(13.79)
        _set_cell_shading(c_logo, "FFFFFF")   # White card rule on dark background (StatsolBI Slide 6)
        _set_cell_shading(c_info, HEX_FOREST)
        _set_cell_margins(c_logo, top=120, bottom=120, left=120, right=120)
        _set_cell_margins(c_info, top=140, bottom=140, left=180, right=160)
        c_logo.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_info.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p_logo = c_logo.paragraphs[0]
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(0)
        if self.assets.logo_official.exists():
            p_logo.add_run().add_picture(str(self.assets.logo_official), width=Cm(2.4))

        p_info = c_info.paragraphs[0]
        p_info.paragraph_format.space_after = Pt(2)
        r_kicker = p_info.add_run(f"STATSOLBI · {self.meta.category.upper()} · {self.meta.code}\n")
        r_kicker.bold = True
        r_kicker.font.name = FONT_PRIMARY
        r_kicker.font.size = Pt(8)
        r_kicker.font.color.rgb = RGBColor(0x8A, 0x91, 0x9E)

        r_h = p_info.add_run(f"{self.meta.title}\n")
        r_h.bold = True
        r_h.font.name = FONT_PRIMARY
        r_h.font.size = Pt(14)
        r_h.font.color.rgb = RGB_WHITE

        r_s = p_info.add_run(self.meta.subtitle)
        r_s.font.name = FONT_PRIMARY
        r_s.font.size = Pt(9)
        r_s.font.color.rgb = RGBColor(0xD9, 0xDB, 0xDE)

        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(3)

        # Clean Legal Metadata Grid (Strictly Required Legal Data Only)
        if self.meta.client_facing:
            meta_rows = [
                ("Proveedor / Marca", "StatsolBI & DagroBI", "NIT Oficial (Colombia)", "1019606600-1"),
                ("Referencia", self.meta.code, "Versión / Fecha", f"v{self.meta.version} · {self.meta.date}"),
                ("Régimen Tributario", "No Responsable de IVA (≤ $54M anuales)", "Domicilio / Contacto", "Bogotá D.C. · contacto@dagrobi.com"),
                ("Marco Legal", self.meta.standards, "Jurisdicción", "República de Colombia"),
            ]
        else:
            meta_rows = [
                ("Entidad / Unidades", f"StatsolBI & DagroBI ({self.meta.unit})", "NIT Oficial", "1019606600-1"),
                ("Código Documental", self.meta.code, "Versión / Fecha", f"v{self.meta.version} · {self.meta.date}"),
                ("Régimen Tributario", "No Responsable de IVA (≤ $54M anuales)", "Retenciones", "11% (10% ReteFuente + 1% ReteICA)"),
                ("Normativa Aplicable", self.meta.standards, "Responsable", f"{self.meta.custodian} / {self.meta.approver}"),
            ]
        tbl = self.doc.add_table(rows=len(meta_rows), cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color=HEX_BORDER, sz="4")
        widths = (Cm(3.2), Cm(5.5), Cm(3.4), Cm(5.09))
        for r_idx, (k1, v1, k2, v2) in enumerate(meta_rows):
            row = tbl.rows[r_idx]
            _set_row_cant_split(row)
            vals = (k1, v1, k2, v2)
            for c_idx, val in enumerate(vals):
                cell = row.cells[c_idx]
                cell.width = widths[c_idx]
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                _set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
                if c_idx in (0, 2):
                    _set_cell_shading(cell, HEX_EMERALD_SOFT)
                else:
                    _set_cell_shading(cell, "FFFFFF")
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                run = p.add_run(val)
                run.font.name = FONT_PRIMARY
                run.font.size = Pt(8.5)
                if c_idx in (0, 2):
                    run.bold = True
                    run.font.color.rgb = RGB_FOREST
                else:
                    run.font.color.rgb = RGB_INK

        sp2 = self.doc.add_paragraph()
        sp2.paragraph_format.space_after = Pt(4)

    def add_section(self, title: str) -> None:
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(11)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        p_pr = p._p.get_or_add_pPr()
        p_bdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:bottom w:val="single" w:sz="8" w:space="2" w:color="{HEX_EMERALD}"/>'
            f"</w:pBdr>"
        )
        p_pr.append(p_bdr)
        run = p.add_run(title)
        run.bold = True
        run.font.name = FONT_PRIMARY
        run.font.size = Pt(11.5)
        run.font.color.rgb = RGB_FOREST

    def add_subsection(self, title: str) -> None:
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.bold = True
        run.font.name = FONT_PRIMARY
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGB_EMERALD

    def add_paragraph(self, text: str, bold_prefix: str | None = None, italic: bool = False) -> None:
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4.5)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.name = FONT_PRIMARY
            rb.font.size = Pt(9.8)
            rb.font.color.rgb = RGB_FOREST
        r = p.add_run(text)
        r.italic = italic
        r.font.name = FONT_PRIMARY
        r.font.size = Pt(9.8)
        r.font.color.rgb = RGB_INK

    def add_bullets(self, items: Iterable[str | tuple[str, str]]) -> None:
        for item in items:
            p = self.doc.add_paragraph(style="List Bullet")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(3)
            if isinstance(item, tuple):
                prefix, body = item
                rb = p.add_run(prefix)
                rb.bold = True
                rb.font.name = FONT_PRIMARY
                rb.font.size = Pt(9.6)
                rb.font.color.rgb = RGB_FOREST
                r = p.add_run(body)
            else:
                r = p.add_run(item)
            r.font.name = FONT_PRIMARY
            r.font.size = Pt(9.6)
            r.font.color.rgb = RGB_INK

    def add_callout(self, title: str, body: str, kind: str = "info") -> None:
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.rows[0].cells[0]
        cell.width = Cm(17.19)
        _set_row_cant_split(tbl.rows[0])
        bg = HEX_WARN_BG if kind == "warning" else HEX_EMERALD_SOFT
        border_col = HEX_WARN_BORDER if kind == "warning" else HEX_EMERALD
        title_rgb = RGB_WARN if kind == "warning" else RGB_FOREST
        _set_cell_shading(cell, bg)
        _set_cell_margins(cell, top=90, bottom=90, left=140, right=140)
        tc_pr = cell._tc.get_or_add_tcPr()
        tc_pr.append(
            parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{border_col}"/>'
                f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_col}"/>'
                f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{border_col}"/>'
                f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_col}"/>'
                f"</w:tcBorders>"
            )
        )
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(0)
        rt = p.add_run(f"{title}: ")
        rt.bold = True
        rt.font.name = FONT_PRIMARY
        rt.font.size = Pt(9.3)
        rt.font.color.rgb = title_rgb
        rb = p.add_run(body)
        rb.font.name = FONT_PRIMARY
        rb.font.size = Pt(9.2)
        rb.font.color.rgb = RGB_INK

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)

    def add_table(
        self,
        headers: Sequence[str],
        rows: Sequence[Sequence[str]],
        col_widths_cm: Sequence[float] | None = None,
        right_align_cols: set[int] | None = None,
    ) -> None:
        right_align_cols = right_align_cols or set()
        tbl = self.doc.add_table(rows=len(rows) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color=HEX_BORDER, sz="4")

        # Header row
        hdr_row = tbl.rows[0]
        _set_row_header(hdr_row)
        _set_row_cant_split(hdr_row)
        for idx, text in enumerate(headers):
            cell = hdr_row.cells[idx]
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[idx])
            _set_cell_shading(cell, HEX_FOREST)
            _set_cell_margins(cell, top=75, bottom=75, left=85, right=85)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if idx in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(text)
            r.bold = True
            r.font.name = FONT_PRIMARY
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGB_WHITE

        # Data rows
        for r_idx, row_vals in enumerate(rows):
            row = tbl.rows[r_idx + 1]
            _set_row_cant_split(row)
            is_total = bool(row_vals and str(row_vals[0]).upper().startswith("TOTAL"))
            bg = HEX_EMERALD_SOFT if is_total else (HEX_BONE if r_idx % 2 == 1 else "FFFFFF")
            for c_idx, val in enumerate(row_vals):
                cell = row.cells[c_idx]
                if col_widths_cm:
                    cell.width = Cm(col_widths_cm[c_idx])
                _set_cell_shading(cell, bg)
                _set_cell_margins(cell, top=60, bottom=60, left=85, right=85)
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(str(val))
                r.font.name = FONT_PRIMARY
                r.font.size = Pt(8.4)
                if is_total or c_idx == 0:
                    r.bold = True
                    r.font.color.rgb = RGB_FOREST if is_total else RGB_INK
                else:
                    r.font.color.rgb = RGB_INK

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)

    def add_wompi_payment_box(self) -> None:
        """Insert official Wompi Bancolombia checkout block with embedded QR code."""
        tbl = self.doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color=HEX_EMERALD, sz="6")
        _set_row_cant_split(tbl.rows[0])
        c_text, c_qr = tbl.rows[0].cells
        c_text.width = Cm(13.19)
        c_qr.width = Cm(4.0)
        _set_cell_shading(c_text, HEX_BONE)
        _set_cell_shading(c_qr, "FFFFFF")
        _set_cell_margins(c_text, top=90, bottom=90, left=120, right=120)
        _set_cell_margins(c_qr, top=80, bottom=80, left=80, right=80)
        c_text.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_qr.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p = c_text.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        rt = p.add_run("CANAL OFICIAL DE RECAUDO — WOMPI BANCOLOMBIA (P-MIS-04)\n")
        rt.bold = True
        rt.font.name = FONT_PRIMARY
        rt.font.size = Pt(9.5)
        rt.font.color.rgb = RGB_FOREST

        lines = [
            "• Enlace oficial de pago: https://checkout.wompi.co/l/VPOS_RzGW6s",
            "• Medios habilitados: PSE, Tarjeta Crédito/Débito, Nequi y Botón Bancolombia.",
            "• Trazabilidad contable: Indicar el Código Contable CONT-YYYY-XXXX en la referencia.",
            "• Regla de emisión: Se admiten abonos parciales; la Factura Electrónica DIAN oficial se emite tras verificar el 100% del pago (o según acuerdo de crédito aprobado por DIR).",
        ]
        for line in lines:
            rl = p.add_run(f"{line}\n")
            rl.font.name = FONT_PRIMARY
            rl.font.size = Pt(8.6)
            rl.font.color.rgb = RGB_INK

        pq = c_qr.paragraphs[0]
        pq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pq.paragraph_format.space_after = Pt(2)
        if self.assets.wompi_qr.exists():
            pq.add_run().add_picture(str(self.assets.wompi_qr), width=Cm(2.7))
        rq = pq.add_run("\nEscanear QR Wompi")
        rq.bold = True
        rq.font.name = FONT_PRIMARY
        rq.font.size = Pt(7.5)
        rq.font.color.rgb = RGB_EMERALD

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)

    def add_audit_and_signature_block(
        self,
        left_party: str,
        right_party: str,
        left_role: str = "Representante Legal / Dirección General (DIR)",
        right_role: str = "Representante Legal / Cargo",
    ) -> None:
        self.add_section("CONTROL DE VERSIONES, AUDITORÍA Y FIRMAS")
        self.add_table(
            headers=("Versión", "Fecha", "Descripción del Cambio", "Elaboró / Revisó", "Aprobó"),
            rows=[
                (
                    f"v{self.meta.version}",
                    self.meta.date,
                    "Emisión formal auditable en formato Word corporativo alineada a normativa colombiana 2026.",
                    "Área Legal & Contable (HR-FIN)",
                    self.meta.approver,
                )
            ],
            col_widths_cm=(1.8, 2.3, 7.29, 3.3, 2.5),
        )

        sig = self.doc.add_table(rows=1, cols=2)
        sig.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(sig, color=HEX_BORDER, sz="4")
        _set_row_cant_split(sig.rows[0])
        for idx, (party, role) in enumerate(((left_party, left_role), (right_party, right_role))):
            cell = sig.rows[0].cells[idx]
            cell.width = Cm(8.595)
            _set_cell_shading(cell, "FFFFFF")
            _set_cell_margins(cell, top=110, bottom=110, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r_hdr = p.add_run(f"{party}\n\n\n")
            r_hdr.bold = True
            r_hdr.font.name = FONT_PRIMARY
            r_hdr.font.size = Pt(9.2)
            r_hdr.font.color.rgb = RGB_FOREST
            r_line = p.add_run("________________________________________\n")
            r_line.font.name = FONT_PRIMARY
            r_line.font.size = Pt(9)
            r_line.font.color.rgb = RGB_MUTED
            r_fields = p.add_run(
                f"Nombre: [COMPLETAR]\n"
                f"Documento / C.C.: [COMPLETAR — Custodiar en Drive Privado]\n"
                f"Cargo: {role}\n"
                f"Fecha y Ciudad: Bogotá D.C., [COMPLETAR: YYYY-MM-DD]"
            )
            r_fields.font.name = FONT_PRIMARY
            r_fields.font.size = Pt(8.5)
            r_fields.font.color.rgb = RGB_INK

    def add_client_wompi_box(self, reference: str = "") -> None:
        """Client-facing Wompi Bancolombia payment block with embedded QR code."""
        tbl = self.doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color=HEX_EMERALD, sz="6")
        _set_row_cant_split(tbl.rows[0])
        c_text, c_qr = tbl.rows[0].cells
        c_text.width = Cm(13.19)
        c_qr.width = Cm(4.0)
        _set_cell_shading(c_text, HEX_BONE)
        _set_cell_shading(c_qr, "FFFFFF")
        _set_cell_margins(c_text, top=90, bottom=90, left=120, right=120)
        _set_cell_margins(c_qr, top=80, bottom=80, left=80, right=80)
        c_text.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_qr.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p = c_text.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        rt = p.add_run("CANAL OFICIAL DE PAGO — WOMPI BANCOLOMBIA\n")
        rt.bold = True
        rt.font.name = FONT_PRIMARY
        rt.font.size = Pt(9.5)
        rt.font.color.rgb = RGB_FOREST

        clean_ref = reference.strip() if reference and "{{" not in reference else ""
        ref_line = (
            f"• Referencia de pago: {clean_ref} (indicar razón social del Cliente y esta referencia)."
            if clean_ref
            else "• Referencia de pago: Indicar la razón social del Cliente y el número de Orden de Servicio."
        )
        lines = [
            "• Enlace seguro de pago: https://checkout.wompi.co/l/VPOS_RzGW6s",
            "• Medios aceptados: PSE, Tarjeta de Crédito/Débito, Nequi y Botón Bancolombia.",
            ref_line,
            "• Facturación Electrónica DIAN: Emitida formalmente conforme al cronograma de pago acordado.",
        ]
        for line in lines:
            rl = p.add_run(f"{line}\n")
            rl.font.name = FONT_PRIMARY
            rl.font.size = Pt(8.6)
            rl.font.color.rgb = RGB_INK

        pq = c_qr.paragraphs[0]
        pq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pq.paragraph_format.space_after = Pt(2)
        if self.assets.wompi_qr.exists():
            pq.add_run().add_picture(str(self.assets.wompi_qr), width=Cm(2.7))
        rq = pq.add_run("\nEscanear QR Wompi")
        rq.bold = True
        rq.font.name = FONT_PRIMARY
        rq.font.size = Pt(7.5)
        rq.font.color.rgb = RGB_EMERALD

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)

    def add_client_signature_block(
        self,
        left_party: str = "POR STATSOLBI & DAGROBI",
        right_party: str = "POR EL CLIENTE",
        left_role: str = "Representante Legal — NIT 1019606600-1",
        right_role: str = "Representante Legal / Autorizado",
        left_name: str = "",
        left_doc: str = "NIT 1019606600-1",
        right_name: str = "",
        right_doc: str = "",
        sign_date: str = "",
        sign_city: str = "Bogotá D.C.",
    ) -> None:
        clean_city = sign_city.strip() if sign_city and "{{" not in sign_city else "Bogotá D.C."
        self.add_section("SUSCRIPCIÓN Y ACEPTACIÓN DE LAS PARTES")
        self.add_paragraph(
            f"En señal de conformidad y aceptación plena de todo lo aquí estipulado, las partes suscriben el presente documento en la ciudad de {clean_city}, República de Colombia, reconociendo plena validez jurídica, probatoria y mérito ejecutivo a la firma autógrafa, electrónica o digital conforme a la Ley 527 de 1999 y el Decreto 2364 de 2012."
        )
        sig = self.doc.add_table(rows=1, cols=2)
        sig.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(sig, color=HEX_BORDER, sz="4")
        _set_row_cant_split(sig.rows[0])

        def _fmt_val(v: str, fallback: str) -> str:
            s = (v or "").strip()
            return s if s and "{{" not in s else fallback

        clean_date = _fmt_val(sign_date, "____ / ____ / 202__")
        sides = (
            (
                left_party,
                _fmt_val(left_role, "Representante Legal — NIT 1019606600-1"),
                _fmt_val(left_name, "Representación Legal StatsolBI & DagroBI"),
                _fmt_val(left_doc, "NIT 1019606600-1"),
            ),
            (
                right_party,
                _fmt_val(right_role, "Representante Legal / Autorizado"),
                _fmt_val(right_name, "_________________________________"),
                _fmt_val(right_doc, "__________________"),
            ),
        )
        for idx, (party, role, s_name, s_doc) in enumerate(sides):
            cell = sig.rows[0].cells[idx]
            cell.width = Cm(8.595)
            _set_cell_shading(cell, "FFFFFF")
            _set_cell_margins(cell, top=115, bottom=115, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r_hdr = p.add_run(f"{party}\n\n\n")
            r_hdr.bold = True
            r_hdr.font.name = FONT_PRIMARY
            r_hdr.font.size = Pt(9.2)
            r_hdr.font.color.rgb = RGB_FOREST
            r_line = p.add_run("________________________________________\n")
            r_line.font.name = FONT_PRIMARY
            r_line.font.size = Pt(9)
            r_line.font.color.rgb = RGB_MUTED
            r_fields = p.add_run(
                f"Nombre: {s_name}\n"
                f"Documento / NIT: {s_doc}\n"
                f"Cargo: {role}\n"
                f"Ciudad y Fecha: {clean_city}, {clean_date}"
            )
            r_fields.font.name = FONT_PRIMARY
            r_fields.font.size = Pt(8.5)
            r_fields.font.color.rgb = RGB_INK

    def save(self, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(output_path))
        return output_path

    def save_to_bytes(self) -> bytes:
        buf = BytesIO()
        self.doc.save(buf)
        return buf.getvalue()


def build_docx_from_spec(spec: dict[str, Any], assets: BrandAssets) -> bytes:
    """Render an editable legal/commercial document JSON specification into a styled .docx."""
    meta = DocumentMeta(
        code=str(spec.get("code", "DOC-2026")),
        title=str(spec.get("title", "Documento Corporativo")),
        subtitle=str(spec.get("subtitle", "StatsolBI · Datos, BI y software que resuelven")),
        version=str(spec.get("version", "2.0")),
        date=str(spec.get("date", "2026-12-27")),
        unit=str(spec.get("unit", "STATSOLBI & DAGROBI")),
        category=str(spec.get("category", "Documento Legal B2B")),
        bpmn_process="",
        standards=str(spec.get("standards", "Código de Comercio · Estatuto Tributario Colombia · Ley 1581 de 2012")),
        custodian="StatsolBI & DagroBI",
        client_facing=bool(spec.get("client_facing", True)),
    )
    builder = CorporateDocBuilder(meta, assets)

    for section in spec.get("sections", []):
        heading = str(section.get("heading", "")).strip()
        if heading:
            builder.add_section(heading)
        body = str(section.get("body", "")).strip()
        if body:
            for paragraph in [p.strip() for p in body.split("\n\n") if p.strip()]:
                builder.add_paragraph(paragraph)
        bullets = section.get("bullets") or []
        if bullets:
            builder.add_bullets([str(b) for b in bullets if str(b).strip()])
        table = section.get("table")
        if isinstance(table, dict) and table.get("headers") and table.get("rows"):
            headers = tuple(str(h) for h in table["headers"])
            rows = [tuple(str(c) for c in r) for r in table["rows"]]
            col_w = tuple(float(w) for w in table.get("col_widths_cm", [])) or None
            right_cols = set(table.get("right_align_cols", []))
            builder.add_table(headers=headers, rows=rows, col_widths_cm=col_w, right_align_cols=right_cols)
        callout = section.get("callout")
        if isinstance(callout, dict) and callout.get("body"):
            builder.add_callout(
                str(callout.get("title", "NOTA LEGAL")),
                str(callout.get("body", "")),
                kind=str(callout.get("kind", "info")),
            )

    if spec.get("include_wompi", False):
        wompi_ref = str(spec.get("payment_reference") or spec.get("code") or "")
        builder.add_client_wompi_box(reference=wompi_ref)
    if spec.get("include_signatures", True):
        builder.add_client_signature_block(
            left_party=str(spec.get("left_party", "POR STATSOLBI & DAGROBI")),
            right_party=str(spec.get("right_party", "POR EL CLIENTE")),
            left_role=str(spec.get("left_role", "Representante Legal — NIT 1019606600-1")),
            right_role=str(spec.get("right_role", "Representante Legal / Autorizado")),
            left_name=str(spec.get("left_signer_name", "")),
            left_doc=str(spec.get("left_signer_doc", "NIT 1019606600-1")),
            right_name=str(spec.get("right_signer_name", "")),
            right_doc=str(spec.get("right_signer_doc", "")),
            sign_date=str(spec.get("date", "")),
            sign_city=str(spec.get("sign_city", "Bogotá D.C.")),
        )
    return builder.save_to_bytes()
