"""Demostración ejecutable de punta a punta para comercializadora-xyz sin requerir Docker."""

from __future__ import annotations

import json
import os
import secrets
import sys
from pathlib import Path

os.environ.setdefault("BI_PII_HMAC_KEY", secrets.token_hex(32))

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.new_tenant import provision_tenant_from_manifest  # noqa: E402
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository  # noqa: E402
from src.bi_empresarial.agents.customization import (  # noqa: E402
    DashboardCustomizationAgent,
    apply_approved_patch,
)
from src.bi_empresarial.dashboards.generator import DashboardGenerator  # noqa: E402
from src.bi_empresarial.insights.engine import StatisticalInsightsEngine  # noqa: E402
from src.bi_empresarial.kpi_engine.engine import KPIEngine  # noqa: E402
from src.bi_empresarial.reporting.renderer import ExecutiveReportRenderer  # noqa: E402


def main() -> int:
    example_dir = ROOT / "examples" / "comercializadora_xyz"
    manifest = example_dir / "manifest.yaml"
    out_dir = example_dir / "output"
    repo = InMemoryBiRepository()

    summary = provision_tenant_from_manifest(
        manifest,
        output_dir=out_dir,
        assets_dir=example_dir,
        data_dir=example_dir,
        tenant_id=101,
        repo=repo,
    )

    spec = repo.get_latest_client_spec(101)
    assert spec is not None
    records = repo.list_canonical_records(101)
    datasets = {"finanzas": [], "contabilidad": [], "talento_humano": []}
    for dom, _per, payload in records:
        datasets[dom].append(payload)

    kpis = KPIEngine().compute_for_spec(
        spec=spec,
        datasets_by_domain=datasets,
        period="acumulado",
        source_names={
            "finanzas": "finanzas.csv",
            "contabilidad": "contabilidad.csv",
            "talento_humano": "empleados.csv",
        },
        viewer_role="rrhh",
    )
    insights = StatisticalInsightsEngine().generate_from_kpis(kpis)
    dash = DashboardGenerator().build(
        spec=spec,
        kpis=kpis,
        insights=insights,
        period="acumulado",
        available_periods=["acumulado", "2026-09", "2026-10", "2026-11"],
    )

    agent = DashboardCustomizationAgent()
    proposal = agent.propose_patch(
        instruction="agrega rotación por área",
        current_spec=dash,
        kpis_by_id={k.kpi_id: k for k in kpis},
    )
    patched_dash = apply_approved_patch(dash, proposal.patch, approved_by_human=True)

    renderer = ExecutiveReportRenderer()
    html_report = renderer.render(patched_dash, output_format="html")
    pdf_report = renderer.render(patched_dash, output_format="pdf")

    tenant_out = out_dir / "comercializadora-xyz"
    (tenant_out / "reporte_ejecutivo.html").write_text(str(html_report), encoding="utf-8")
    (tenant_out / "reporte_ejecutivo.pdf").write_bytes(bytes(pdf_report))

    print(
        json.dumps(
            {
                "tenant_summary": summary,
                "nl_patch_changes": proposal.preview_changes,
                "patched_spec_version": patched_dash.spec_version,
                "report_html": str(tenant_out / "reporte_ejecutivo.html"),
                "report_pdf": str(tenant_out / "reporte_ejecutivo.pdf"),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
