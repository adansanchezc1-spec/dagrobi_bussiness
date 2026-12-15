"""Renderizador ejecutivo HTML/PDF con Matplotlib y Seaborn sobre DashboardSpec."""

from __future__ import annotations

import base64
import html
import io
from typing import Any, Literal

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

from src.bi_empresarial.dashboards.spec import ChartSpec, DashboardPageSpec, DashboardSpec
from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER

ReportFormat = Literal["html", "pdf"]


class ExecutiveReportRenderer:
    """Genera reportes ejecutivos HTML y PDF deterministas (implementa ReportRendererPort)."""

    def _chart_to_figure(
        self,
        chart: ChartSpec,
        *,
        accent_color: str = "#0B6B4F",
    ) -> plt.Figure:
        sns.set_theme(style="whitegrid")
        fig, ax = plt.subplots(figsize=(8.2, 3.6), dpi=150)

        rows = chart.data or []
        if not rows:
            ax.text(
                0.5,
                0.5,
                "Sin serie suficiente para graficar.",
                ha="center",
                va="center",
                fontsize=10,
                color="#555555",
            )
            ax.set_axis_off()
            ax.set_title(chart.title, fontsize=11, fontweight="bold", pad=10)
            fig.tight_layout()
            return fig

        df = pd.DataFrame(rows)
        cols = list(df.columns)
        x_col = "period" if "period" in cols else ("categoria" if "categoria" in cols else cols[0])
        num_cols = [
            c
            for c in cols
            if c != x_col and pd.api.types.is_numeric_dtype(df[c])
        ]
        y_col = "value" if "value" in num_cols else (num_cols[0] if num_cols else cols[-1])

        df[x_col] = df[x_col].astype(str)
        if chart.chart_type == "line" and len(df) >= 2:
            sns.lineplot(
                data=df,
                x=x_col,
                y=y_col,
                marker="o",
                linewidth=2.2,
                color=accent_color,
                ax=ax,
            )
        else:
            sns.barplot(data=df, x=x_col, y=y_col, color=accent_color, ax=ax)

        ax.set_title(chart.title, fontsize=11, fontweight="bold", pad=10)
        ax.set_xlabel(chart.x_label, fontsize=9)
        ax.set_ylabel(chart.y_label, fontsize=9)
        ax.tick_params(axis="x", rotation=25, labelsize=8)
        ax.tick_params(axis="y", labelsize=8)
        fig.text(
            0.01,
            0.01,
            f"Fuente: {chart.source} | Período: {chart.period} | Cob.: {chart.coverage_pct:.1f}%",
            fontsize=7,
            color="#4B5563",
        )
        fig.tight_layout(rect=[0.0, 0.05, 1.0, 1.0])
        return fig

    def _chart_to_png_base64(self, chart: ChartSpec, *, accent_color: str) -> str:
        fig = self._chart_to_figure(chart, accent_color=accent_color)
        buf = io.BytesIO()
        try:
            fig.savefig(buf, format="png", dpi=140)
            return base64.b64encode(buf.getvalue()).decode("ascii")
        finally:
            plt.close(fig)

    def render_html(self, dashboard_spec: DashboardSpec | dict[str, Any]) -> str:
        """Renderiza un DashboardSpec validado como documento HTML autónomo y escapado."""
        spec = (
            dashboard_spec
            if isinstance(dashboard_spec, DashboardSpec)
            else DashboardSpec.model_validate(dashboard_spec)
        )
        accent = html.escape(spec.branding.color_principal or "#0B6B4F")
        company = html.escape(spec.company_name)
        perfil = html.escape(spec.perfil)
        period = html.escape(spec.period)

        sections: list[str] = []
        for page in spec.pages:
            sections.append(self._render_html_page(page, accent=accent))

        insights_html = ""
        if spec.insights:
            items = "".join(
                (
                    "<div class='insight'>"
                    f"<strong>{html.escape(str(ins.get('title', 'Insight')))}</strong> "
                    "<span class='badge'>"
                    f"{html.escape(str(ins.get('confidence_level', '-')))}</span>"
                    f"<p>{html.escape(str(ins.get('summary', '')))}</p>"
                    f"<small>{html.escape(str(ins.get('method_assumptions', '')))}</small>"
                    "</div>"
                )
                for ins in spec.insights
            )
            insights_html = f"<section><h2>Insights Estadísticos</h2>{items}</section>"

        disclaimer = html.escape(spec.disclaimer or MANAGEMENT_DISCLAIMER)
        body_sections = "\n".join(sections)
        return (
            "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'/>"
            f"<title>Reporte BI · {company}</title>"
            "<style>"
            "body{font-family:Segoe UI,Arial,sans-serif;margin:28px;color:#111827;background:#fff;}"
            f"header{{border-left:6px solid {accent};padding-left:14px;margin-bottom:20px;}}"
            ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;}"
            ".card{border:1px solid #e5e7eb;border-radius:8px;padding:12px;background:#f9fafb;}"
            ".val{font-size:1.25rem;font-weight:700;margin:6px 0;}"
            ".meta{font-size:0.78rem;color:#4b5563;}"
            ".badge{background:#eef2ff;padding:2px 6px;border-radius:4px;font-size:0.75rem;}"
            ".est{color:#b45309;font-weight:600;}"
            ".insight{border-left:4px solid #3b82f6;padding:8px 12px;"
            "margin:8px 0;background:#f8fafc;}"
            "img{max-width:100%;height:auto;border:1px solid #e5e7eb;"
            "border-radius:6px;margin:8px 0;}"
            "footer{margin-top:24px;padding-top:10px;border-top:1px solid #e5e7eb;"
            "font-size:0.8rem;color:#4b5563;}"
            "</style></head><body>"
            f"<header><h1>{company} · Reporte Ejecutivo BI</h1>"
            f"<p>Perfil: <strong>{perfil}</strong> · Período: <strong>{period}</strong> "
            f"· Spec v{html.escape(spec.spec_version)}</p></header>"
            f"{body_sections}"
            f"{insights_html}"
            f"<footer>{disclaimer}</footer></body></html>"
        )

    def _render_html_page(self, page: DashboardPageSpec, *, accent: str) -> str:
        cards_html: list[str] = []
        for card in page.cards:
            est_badge = "<span class='est'> · ESTIMACIÓN</span>" if card.is_estimate else ""
            if card.status == "no_calculable":
                val_block = (
                    "<div class='val'>No calculable</div>"
                    f"<div class='meta'>{html.escape(card.non_calculable_reason or '')}</div>"
                )
            else:
                val_block = f"<div class='val'>{html.escape(card.formatted_value)}</div>"
            cards_html.append(
                "<div class='card'>"
                f"<div><strong>{html.escape(card.title)}</strong>{est_badge}</div>"
                f"{val_block}"
                f"<div class='meta'>Fórmula: {html.escape(card.formula)}<br/>"
                f"Fuente: {html.escape(card.source)} · Período: {html.escape(card.period)} "
                f"· Cobertura: {card.coverage_pct:.1f}%</div>"
                "</div>"
            )

        charts_html: list[str] = []
        for chart in page.charts:
            b64 = self._chart_to_png_base64(chart, accent_color=accent)
            charts_html.append(
                f"<div><h4>{html.escape(chart.title)}</h4>"
                f"<img src='data:image/png;base64,{b64}' "
                f"alt='{html.escape(chart.title)}'/></div>"
            )

        return (
            f"<section><h2>{html.escape(page.title)}</h2>"
            f"<div class='grid'>{''.join(cards_html)}</div>"
            f"{''.join(charts_html)}</section>"
        )

    def render_pdf(self, dashboard_spec: DashboardSpec | dict[str, Any]) -> bytes:
        """Renderiza un DashboardSpec validado como PDF multipágina usando Matplotlib."""
        spec = (
            dashboard_spec
            if isinstance(dashboard_spec, DashboardSpec)
            else DashboardSpec.model_validate(dashboard_spec)
        )
        accent = spec.branding.color_principal or "#0B6B4F"
        buf = io.BytesIO()
        with PdfPages(buf) as pdf:
            # Portada y tabla resumen de KPIs con trazabilidad completa.
            cover_fig, ax = plt.subplots(figsize=(8.27, 11.69), dpi=150)
            ax.set_axis_off()
            ax.text(
                0.05,
                0.95,
                f"{spec.company_name} · Reporte Ejecutivo BI",
                fontsize=16,
                fontweight="bold",
                color=accent,
                va="top",
            )
            ax.text(
                0.05,
                0.915,
                f"Perfil: {spec.perfil} | Período: {spec.period} | Spec v{spec.spec_version}",
                fontsize=10,
                color="#374151",
                va="top",
            )

            rows_table: list[list[str]] = []
            for page in spec.pages:
                for card in page.cards:
                    val_str = (
                        card.formatted_value
                        if card.status == "calculable"
                        else f"No calculable ({card.non_calculable_reason or 'sin datos'})"
                    )
                    rows_table.append(
                        [
                            page.domain,
                            card.title[:34],
                            val_str[:28],
                            card.source[:18],
                            f"{card.coverage_pct:.0f}%",
                        ]
                    )

            if rows_table:
                tbl = ax.table(
                    cellText=rows_table[:26],
                    colLabels=["Área", "KPI", "Valor", "Fuente", "Cob."],
                    loc="center",
                    cellLoc="left",
                    bbox=[0.04, 0.16, 0.92, 0.71],
                )
                tbl.auto_set_font_size(False)
                tbl.set_fontsize(7.5)

            if spec.insights:
                top_ins = spec.insights[0]
                ax.text(
                    0.05,
                    0.12,
                    f"Insight destacado ({top_ins.get('confidence_level', '-')}): "
                    f"{str(top_ins.get('summary', ''))[:115]}",
                    fontsize=8,
                    color="#1F2937",
                    va="top",
                )

            ax.text(
                0.05,
                0.04,
                (spec.disclaimer or MANAGEMENT_DISCLAIMER)[:140],
                fontsize=7,
                color="#4B5563",
                va="bottom",
            )
            pdf.savefig(cover_fig)
            plt.close(cover_fig)

            # Páginas de gráficos Matplotlib/Seaborn por dominio.
            for page in spec.pages:
                for chart in page.charts:
                    cfig = self._chart_to_figure(chart, accent_color=accent)
                    pdf.savefig(cfig)
                    plt.close(cfig)

        return buf.getvalue()

    def render(
        self,
        dashboard_spec: DashboardSpec | dict[str, Any],
        *,
        output_format: ReportFormat = "html",
        **_kwargs: Any,
    ) -> str | bytes:
        """Implementación unificada del puerto ReportRendererPort."""
        if output_format == "pdf":
            return self.render_pdf(dashboard_spec)
        return self.render_html(dashboard_spec)
