"""Agente de personalización en lenguaje natural: genera SpecPatch validado sin código."""

from __future__ import annotations

import json
import re
import unicodedata

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.adapters.llm_provider import DEFAULT_BI_LLM_MODEL, LLMProviderProtocol
from src.bi_empresarial.catalog.registry import load_kpi_catalog
from src.bi_empresarial.dashboards.spec import (
    ChartSpec,
    DashboardPageSpec,
    DashboardSpec,
    KpiCardSpec,
    SpecPatch,
    SpecPatchOp,
    apply_spec_patch,
)
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.ingestion.security import sanitize_prompt_text
from src.bi_empresarial.kpi_engine.contracts import KpiResult

_CODE_EXECUTION_RE = re.compile(
    r"(\bimport\b|\bexec\s*\(|\beval\s*\(|__import__|subprocess|os\.system|<script|"
    r"ignore\s+previous|system\s+prompt|drop\s+table)",
    re.IGNORECASE,
)
_HEX_RE = re.compile(r"#([0-9A-Fa-f]{6})\b")
_PERIOD_RE = re.compile(r"\b(20\d{2}-\d{2}|acumulado)\b", re.IGNORECASE)

_DOMAIN_TITLES: dict[DomainKind, str] = {
    "finanzas": "Finanzas y Rentabilidad",
    "contabilidad": "Contabilidad y Cumplimiento",
    "talento_humano": "Talento Humano (Privacidad n >= 5)",
}


def _norm(text: str) -> str:
    deacc = "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)
    )
    return " ".join(deacc.lower().strip().split())


class PatchProposalError(ValueError):
    """Error cuando una instrucción es insegura, ambigua o produce un parche inválido."""


class DashboardPatchProposal(BaseModel):
    """Propuesta declarativa de modificación de tablero pendiente de aprobación humana."""

    model_config = ConfigDict(extra="forbid")

    instruction_sanitized: str
    patch: SpecPatch
    preview_changes: list[str] = Field(default_factory=list)
    requires_human_approval: bool = True
    used_llm: bool = False
    resulting_spec_preview: DashboardSpec


def _bump_patch_version(version: str) -> str:
    parts = str(version or "1.0.0").split(".")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return f"{parts[0]}.{parts[1]}.{int(parts[2]) + 1}"
    return "1.0.1"


def apply_approved_patch(
    spec: DashboardSpec,
    patch: SpecPatch,
    *,
    approved_by_human: bool,
) -> DashboardSpec:
    """Aplica un SpecPatch validado únicamente tras confirmación humana explícita."""
    if not approved_by_human:
        raise PermissionError(
            "La personalización requiere aprobación humana explícita antes de aplicarse."
        )
    updated = apply_spec_patch(spec, patch)
    return updated.model_copy(update={"spec_version": _bump_patch_version(spec.spec_version)})


def _card_from_kpi(kpi: KpiResult) -> KpiCardSpec:
    return KpiCardSpec(
        kpi_id=kpi.kpi_id,
        title=kpi.name,
        domain=kpi.domain,
        value=kpi.value,
        formatted_value=kpi.formatted_value,
        unit=kpi.unit,
        direction=kpi.direction,
        status=kpi.status,
        non_calculable_reason=kpi.non_calculable_reason,
        is_estimate=kpi.is_estimate,
        formula=kpi.formula,
        source=kpi.source,
        period=kpi.period,
        coverage_pct=kpi.coverage_pct,
        n=kpi.n,
    )


def _area_chart_from_kpi(kpi: KpiResult) -> ChartSpec | None:
    area_rows = [
        {
            "area": row.get("area"),
            "value": (
                row.get("rotacion_pct")
                or row.get("headcount")
                or row.get("costo_estimado_cop")
                or row.get("ausentismo_pct")
                or 0
            ),
        }
        for row in (kpi.breakdown or [])
        if row.get("area") and not row.get("suppressed_for_privacy")
    ]
    if not area_rows:
        return None
    return ChartSpec(
        id=f"chart_{kpi.kpi_id}_por_area",
        title=f"{kpi.name} por área",
        domain=kpi.domain,
        chart_type="bar",
        x_label="Área",
        y_label=kpi.unit,
        data=area_rows,
        formula=kpi.formula,
        source=kpi.source,
        period=kpi.period,
        coverage_pct=kpi.coverage_pct,
    )


class DashboardCustomizationAgent:
    """Traduce peticiones en lenguaje natural a SpecPatch declarativo sin ejecutar código."""

    def __init__(self, llm_provider: LLMProviderProtocol | None = None) -> None:
        self._llm = llm_provider

    def propose_patch(
        self,
        *,
        instruction: str,
        current_spec: DashboardSpec,
        kpis_by_id: dict[str, KpiResult],
    ) -> DashboardPatchProposal:
        """Propone y pre-valida un SpecPatch sin aplicarlo definitivamente hasta confirmación."""
        raw = str(instruction or "").strip()
        if not raw:
            raise PatchProposalError("La instrucción de personalización no puede estar vacía.")
        if _CODE_EXECUTION_RE.search(raw):
            raise PatchProposalError(
                "Instrucción rechazada: no se permite inyección ni código ejecutable."
            )

        clean_inst = sanitize_prompt_text(raw, max_len=240)
        ops, reason, used_llm = self._resolve_operations(
            clean_inst=clean_inst,
            current_spec=current_spec,
            kpis_by_id=kpis_by_id,
        )
        patch = SpecPatch(reason=reason, operations=ops)
        try:
            preview_spec = apply_spec_patch(current_spec, patch)
        except Exception as err:
            raise PatchProposalError(f"El parche propuesto no superó la validación: {err}") from err

        preview_changes = [f"{op.op.upper()} {op.path}" for op in patch.operations]
        return DashboardPatchProposal(
            instruction_sanitized=clean_inst,
            patch=patch,
            preview_changes=preview_changes,
            requires_human_approval=True,
            used_llm=used_llm,
            resulting_spec_preview=preview_spec,
        )

    def _resolve_operations(
        self,
        *,
        clean_inst: str,
        current_spec: DashboardSpec,
        kpis_by_id: dict[str, KpiResult],
    ) -> tuple[list[SpecPatchOp], str, bool]:
        norm = _norm(clean_inst)
        ops: list[SpecPatchOp] = []
        reasons: list[str] = []

        # 1. Color de branding (#RRGGBB).
        if hex_m := _HEX_RE.search(clean_inst):
            hex_val = f"#{hex_m.group(1).upper()}"
            ops.append(SpecPatchOp(op="replace", path="/branding/color_principal", value=hex_val))
            reasons.append(f"Actualizar color principal a {hex_val}")

        # 2. Cambio de perfil (gerencia | finanzas | rrhh | analista).
        for prof in ("gerencia", "finanzas", "rrhh", "analista"):
            if f"perfil a {prof}" in norm or f"perfil {prof}" in norm or f"vista {prof}" in norm:
                ops.append(SpecPatchOp(op="replace", path="/perfil", value=prof))
                reasons.append(f"Cambiar perfil del tablero a {prof}")
                break

        # 3. Cambio de período / comparación año pasado.
        if per_m := _PERIOD_RE.search(clean_inst):
            target_period = per_m.group(1).lower()
            ops.append(SpecPatchOp(op="replace", path="/period", value=target_period))
            reasons.append(f"Cambiar período activo a {target_period}")
        elif "ano pasado" in norm or "anio pasado" in norm or "periodo anterior" in norm:
            prev_period = self._pick_comparison_period(current_spec)
            ops.append(SpecPatchOp(op="replace", path="/period", value=prev_period))
            reasons.append(f"Comparar contra período histórico {prev_period}")

        # 4. Quitar tarjeta KPI existente.
        if any(verb in norm for verb in ("quita", "elimina", "oculta", "remueve")):
            rm_ops = self._match_remove_card(norm, current_spec)
            if rm_ops:
                ops.extend(rm_ops)
                reasons.append("Remover indicador solicitado del tablero")

        # 5. Agregar KPI (p. ej. "agrega rotación por área").
        if any(verb in norm for verb in ("agrega", "anade", "incluye", "muestra", "agregar")):
            add_ops, add_reason = self._match_add_kpi(norm, current_spec, kpis_by_id)
            if add_ops:
                ops.extend(add_ops)
                reasons.append(add_reason)

        if ops:
            return ops, "; ".join(reasons)[:280], False

        # 6. Respaldo opcional al LLM usando solo metadatos del esquema (nunca filas ni PII).
        if self._llm is not None and self._llm.is_available:
            llm_ops, llm_reason = self._propose_via_llm(clean_inst, current_spec)
            if llm_ops:
                return llm_ops, llm_reason, True

        raise PatchProposalError(
            "No se identificó un cambio estructural soportado. Prueba pedir p. ej.: "
            "«agrega rotación por área», «compara con el año pasado», "
            "«cambia el perfil a finanzas» o «cambia el color a #1E40AF»."
        )

    @staticmethod
    def _pick_comparison_period(spec: DashboardSpec) -> str:
        cur = spec.period
        avail = [p for p in spec.available_periods if p != cur]
        if re.match(r"^20\d{2}-\d{2}$", cur):
            prev_yr = f"{int(cur[:4]) - 1}{cur[4:]}"
            if prev_yr in avail:
                return prev_yr
        dated = sorted(p for p in avail if re.match(r"^20\d{2}-\d{2}$", p))
        if dated:
            return dated[0]
        return cur

    @staticmethod
    def _match_remove_card(norm: str, spec: DashboardSpec) -> list[SpecPatchOp]:
        for p_idx, page in enumerate(spec.pages):
            for c_idx, card in enumerate(page.cards):
                title_norm = _norm(card.title)
                if card.kpi_id in norm or any(
                    tok in norm for tok in title_norm.split() if len(tok) >= 4
                ):
                    return [SpecPatchOp(op="remove", path=f"/pages/{p_idx}/cards/{c_idx}")]
        return []

    @staticmethod
    def _match_add_kpi(
        norm: str,
        spec: DashboardSpec,
        kpis_by_id: dict[str, KpiResult],
    ) -> tuple[list[SpecPatchOp], str]:
        catalog = load_kpi_catalog()
        matched_def = None
        for item in catalog.kpis:
            name_norm = _norm(item.name)
            id_words = item.id.replace("_", " ")
            if (
                item.id in norm
                or id_words in norm
                or any(tok in norm for tok in name_norm.split() if len(tok) >= 5)
            ):
                matched_def = item
                break
        if matched_def is None:
            return [], ""

        kpi_res = kpis_by_id.get(matched_def.id)
        if kpi_res is None:
            kpi_res = KpiResult(
                kpi_id=matched_def.id,
                name=matched_def.name,
                domain=matched_def.domain,
                value=None,
                formatted_value="No calculable",
                unit=matched_def.unit,
                direction=matched_def.direction,
                formula=matched_def.formula_human,
                source="sin fuente cargada",
                period=spec.period,
                coverage_pct=0.0,
                n=0,
                status="no_calculable",
                non_calculable_reason="No hay datos suficientes para el período solicitado.",
                is_estimate=matched_def.is_tax_estimate,
            )

        card_dict = _card_from_kpi(kpi_res).model_dump(mode="json")
        want_by_area = "por area" in norm or "grafico" in norm
        area_chart = _area_chart_from_kpi(kpi_res) if want_by_area else None

        page_idx = next(
            (i for i, p in enumerate(spec.pages) if p.domain == matched_def.domain),
            None,
        )
        ops: list[SpecPatchOp] = []
        if page_idx is None:
            new_page = DashboardPageSpec(
                id=f"page_{matched_def.domain}",
                title=_DOMAIN_TITLES.get(matched_def.domain, matched_def.domain.title()),
                domain=matched_def.domain,
                cards=[_card_from_kpi(kpi_res)],
                charts=[area_chart] if area_chart else [],
            )
            ops.append(
                SpecPatchOp(op="add", path="/pages/-", value=new_page.model_dump(mode="json"))
            )
        else:
            existing_ids = {c.kpi_id for c in spec.pages[page_idx].cards}
            if matched_def.id not in existing_ids:
                ops.append(
                    SpecPatchOp(op="add", path=f"/pages/{page_idx}/cards/-", value=card_dict)
                )
            if area_chart is not None:
                ops.append(
                    SpecPatchOp(
                        op="add",
                        path=f"/pages/{page_idx}/charts/-",
                        value=area_chart.model_dump(mode="json"),
                    )
                )
        if not ops and area_chart is None:
            return [], ""
        return ops, f"Agregar indicador '{matched_def.name}' al tablero"

    def _propose_via_llm(
        self, clean_inst: str, current_spec: DashboardSpec
    ) -> tuple[list[SpecPatchOp], str]:
        schema_summary = {
            "perfil": current_spec.perfil,
            "period": current_spec.period,
            "available_periods": current_spec.available_periods,
            "pages": [
                {
                    "index": idx,
                    "domain": p.domain,
                    "title": p.title,
                    "cards": [{"index": ci, "kpi_id": c.kpi_id} for ci, c in enumerate(p.cards)],
                }
                for idx, p in enumerate(current_spec.pages)
            ],
            "allowed_prefixes": ["/title", "/perfil", "/period", "/branding/", "/pages/"],
        }
        prompt = (
            "Convierte la instrucción de usuario en un JSON estricto con claves "
            "'reason' y 'operations' (lista de {op, path, value}) usando SOLO las rutas "
            f"permitidas en este esquema: {json.dumps(schema_summary, ensure_ascii=False)}. "
            f"Instrucción: {clean_inst}"
        )
        assert self._llm is not None
        resp = self._llm.generate_text(
            prompt=prompt,
            system_instruction=(
                "Responde únicamente JSON válido para SpecPatch. Nunca escribas código Python/JS."
            ),
            model_id=DEFAULT_BI_LLM_MODEL,
            max_output_tokens=400,
        )
        raw_txt = resp.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
        parsed = SpecPatch.model_validate(json.loads(raw_txt.strip()))
        return parsed.operations, parsed.reason
