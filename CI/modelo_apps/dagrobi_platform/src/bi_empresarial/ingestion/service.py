"""Servicio de aplicación para onboarding (ClientSpec), ingesta, mapeo y calidad."""

from __future__ import annotations

from typing import Any

from src.bi_empresarial.adapters.bi_repository import BiRepositoryProtocol, DataSourceRecord
from src.bi_empresarial.domain.canonical import get_field_spec
from src.bi_empresarial.domain.client_spec import ClientSpec, ClientSpecInput
from src.bi_empresarial.domain.mapping import (
    MappingConfirmationRequest,
    MappingProposal,
    MappingSpec,
)
from src.bi_empresarial.domain.ports import DomainKind, SecretCipherPort, TabularDataset
from src.bi_empresarial.domain.quality import DataQualityReport
from src.bi_empresarial.ingestion.connectors import CsvXlsxConnector, ReadOnlySqlConnector
from src.bi_empresarial.ingestion.mapper import ColumnMappingAgent, build_confirmed_mapping
from src.bi_empresarial.ingestion.profiler import QualityValidator, parse_date_safe
from src.bi_empresarial.ingestion.security import pseudonymize_identifier, sanitize_prompt_text

_DEFAULT_KPI_SUGGESTIONS: dict[DomainKind, list[str]] = {
    "finanzas": ["margen_ebitda", "ejecucion_presupuestal", "flujo_caja_neto"],
    "contabilidad": ["razon_corriente", "endeudamiento_total", "utilidad_neta"],
    "talento_humano": ["rotacion_personal", "tasa_ausentismo", "costo_nomina_area"],
}


class BiOnboardingIngestionService:
    """Fachada hexagonal que coordina ficha técnica, conectores, mapeo y calidad."""

    def __init__(
        self,
        repository: BiRepositoryProtocol,
        *,
        file_connector: CsvXlsxConnector | None = None,
        sql_connector: ReadOnlySqlConnector | None = None,
        mapper: ColumnMappingAgent | None = None,
        validator: QualityValidator | None = None,
        cipher: SecretCipherPort | None = None,
    ) -> None:
        self._repo = repository
        self._files = file_connector or CsvXlsxConnector()
        self._sql = sql_connector or ReadOnlySqlConnector()
        self._mapper = mapper or ColumnMappingAgent()
        self._validator = validator or QualityValidator()
        self._cipher = cipher

    def save_client_spec(
        self,
        tenant_id: int,
        user_id: int | None,
        payload: ClientSpecInput,
    ) -> ClientSpec:
        """Valida, versiona y audita la ficha técnica del cliente."""
        spec = ClientSpec(
            tenant_id=tenant_id,
            tenant_slug=payload.tenant_slug,
            company_name=payload.company_name,
            sector=payload.sector,
            company_size=payload.company_size,
            country=payload.country,
            platform_stage=payload.platform_stage,
            enabled_modules=payload.enabled_modules,
            custom_modules=payload.custom_modules,
            areas=payload.areas,
            perfil=payload.perfil,
            objectives=payload.objectives,
            priority_kpis=payload.priority_kpis,
            periodicidad=payload.periodicidad,
            ano_fiscal_inicio=payload.ano_fiscal_inicio,
            data_sources=payload.data_sources,
            currency=payload.currency,
            llm_enabled=payload.llm_enabled,
            min_aggregation_n=payload.min_aggregation_n,
            privacidad=payload.privacidad,
            branding=payload.branding,
            limites=payload.limites,
        )
        saved = self._repo.save_client_spec(tenant_id, user_id, spec)
        self._repo.add_audit_log(
            tenant_id=tenant_id,
            user_id=user_id,
            action="client_spec_saved",
            resource_type="client_spec",
            resource_id=str(saved.version),
            details={"spec_hash": saved.compute_hash(), "areas": list(saved.areas)},
        )
        return saved

    def get_latest_client_spec(self, tenant_id: int) -> ClientSpec | None:
        return self._repo.get_latest_client_spec(tenant_id)

    def guided_onboarding_turn(
        self,
        *,
        tenant_id: int,
        message: str,
        current_draft: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Asistente determinístico de onboarding que construye ClientSpec sin generar código."""
        del tenant_id
        draft = dict(current_draft or {})
        clean_msg = sanitize_prompt_text(message, max_len=400)
        lower = clean_msg.lower()

        # Extracción determinista de señales de negocio desde texto libre.
        detected_areas: list[DomainKind] = list(draft.get("areas") or [])
        area_keywords: dict[DomainKind, tuple[str, ...]] = {
            "finanzas": ("finanz", "presupuesto", "flujo", "ebitda", "margen", "tesoreria"),
            "contabilidad": ("contab", "puc", "balance", "asiento", "niif", "libro"),
            "talento_humano": ("talento", "rrhh", "nomina", "nómina", "rotacion", "personal"),
        }
        for domain, kws in area_keywords.items():
            if any(kw in lower for kw in kws) and domain not in detected_areas:
                detected_areas.append(domain)
        if detected_areas:
            draft["areas"] = detected_areas

        for size_key, kws in (
            ("micro", ("micro", "1-10", "pequeñisima")),
            ("pequena", ("pequeña", "pequena", "11-50")),
            ("mediana", ("mediana", "51-200", "pyme")),
            ("grande", ("grande", "200+", "corporativo")),
        ):
            if any(kw in lower for kw in kws):
                draft["company_size"] = size_key

        if not draft.get("sector"):
            for sector_kw in (
                "agroindustria",
                "alimentos",
                "comercio",
                "manufactura",
                "servicios",
                "logistica",
            ):
                if sector_kw in lower:
                    draft["sector"] = sector_kw
                    break

        if clean_msg and not draft.get("company_name") and "empresa " in lower:
            after = clean_msg.split("empresa", 1)[-1].strip(" :.,")
            if 2 <= len(after) <= 80:
                draft["company_name"] = after

        if clean_msg and any(
            kw in lower for kw in ("objetivo", "reducir", "aumentar", "controlar", "medir")
        ):
            objs = list(draft.get("objectives") or [])
            if clean_msg not in objs and len(objs) < 10:
                objs.append(clean_msg[:180])
                draft["objectives"] = objs

        # Sugerir KPIs prioritarios deterministas para las áreas elegidas.
        if draft.get("areas") and not draft.get("priority_kpis"):
            suggested: list[str] = []
            for area in draft["areas"]:
                suggested.extend(_DEFAULT_KPI_SUGGESTIONS.get(area, []))  # type: ignore[arg-type]
            draft["priority_kpis"] = list(dict.fromkeys(suggested))

        missing: list[str] = []
        if not draft.get("company_name"):
            missing.append("nombre de la empresa")
        if not draft.get("sector"):
            missing.append("sector económico")
        if not draft.get("areas"):
            missing.append("áreas prioritarias (finanzas, contabilidad, talento_humano)")

        if missing:
            reply = (
                "Para completar tu ficha técnica necesito conocer: "
                + ", ".join(missing)
                + ". También puedes usar el menú guiado lateral."
            )
            ready = False
        else:
            reply = (
                f"Ficha preliminar lista para {draft['company_name']} ({draft['sector']}). "
                f"Áreas: {', '.join(draft['areas'])}. "
                "Revisa los campos en el formulario y pulsa «Guardar Ficha Técnica»."
            )
            ready = True

        return {
            "reply": reply,
            "draft": draft,
            "missing_fields": missing,
            "ready_to_save": ready,
        }

    def list_sources(self, tenant_id: int) -> list[DataSourceRecord]:
        return self._repo.list_data_sources(tenant_id)

    def ingest_uploaded_file(
        self,
        tenant_id: int,
        user_id: int | None,
        *,
        domain: DomainKind,
        filename: str,
        payload: bytes,
        sheet_name: str | None = None,
        llm_enabled: bool | None = None,
    ) -> dict[str, Any]:
        """Lee CSV/XLSX seguro, perfila, propone mapeo y persiste staging bajo RLS."""
        dataset = self._files.read_tabular(
            filename=filename,
            payload=payload,
            sheet_name=sheet_name,
        )
        source_rec = self._repo.create_data_source(
            tenant_id=tenant_id,
            name=dataset.source_name,
            source_type=dataset.source_format,
            domain=domain,
            encrypted_dsn=None,
            config={
                "columns": list(dataset.columns),
                "row_count": len(dataset.rows),
                "formula_cells_flagged": dataset.formula_cells_flagged,
                "truncated": dataset.truncated,
            },
        )
        self._repo.save_staging_dataset(tenant_id, source_rec.id, dataset)

        spec = self._repo.get_latest_client_spec(tenant_id)
        use_llm = spec.llm_enabled if (llm_enabled is None and spec is not None) else bool(
            True if llm_enabled is None else llm_enabled
        )
        proposal = self._mapper.propose_mapping(
            dataset,
            domain=domain,
            source_id=source_rec.id,
            llm_enabled=use_llm,
        )
        self._repo.save_mapping_proposal(tenant_id, source_rec.id, proposal)

        preliminary = self._validator.validate(
            dataset, domain=domain, mapping=None, source_id=source_rec.id
        )
        self._repo.save_quality_report(tenant_id, source_rec.id, preliminary)
        self._repo.add_audit_log(
            tenant_id=tenant_id,
            user_id=user_id,
            action="source_uploaded",
            resource_type="data_source",
            resource_id=str(source_rec.id),
            details={
                "domain": domain,
                "format": dataset.source_format,
                "rows": len(dataset.rows),
                "formula_cells_flagged": dataset.formula_cells_flagged,
            },
        )
        return {
            "source_id": source_rec.id,
            "name": source_rec.name,
            "domain": domain,
            "source_type": dataset.source_format,
            "row_count": len(dataset.rows),
            "column_count": len(dataset.columns),
            "warnings": list(dataset.warnings),
            "mapping_proposal": proposal.model_dump(mode="json"),
            "preliminary_quality": preliminary.model_dump(mode="json"),
        }

    def register_readonly_db_source(
        self,
        tenant_id: int,
        user_id: int | None,
        *,
        name: str,
        domain: DomainKind,
        dsn: str,
        table_name: str | None = None,
        custom_sql: str | None = None,
        fetch_now: bool = False,
    ) -> dict[str, Any]:
        """Valida consulta de solo lectura, cifra el DSN y opcionalmente extrae muestra."""
        clean_dsn = self._sql.validate_dsn(dsn)
        safe_query = self._sql.build_safe_query(table_name=table_name, custom_sql=custom_sql)
        if self._cipher is None:
            raise RuntimeError("Falta SecretCipherPort para cifrar credenciales de BD.")
        encrypted = self._cipher.encrypt(clean_dsn)

        source_type = "mysql" if clean_dsn.lower().startswith("mysql") else "postgres"
        source_rec = self._repo.create_data_source(
            tenant_id=tenant_id,
            name=name.strip(),
            source_type=source_type,
            domain=domain,
            encrypted_dsn=encrypted,
            config={"safe_query": safe_query, "table_name": table_name},
        )
        self._repo.add_audit_log(
            tenant_id=tenant_id,
            user_id=user_id,
            action="readonly_db_registered",
            resource_type="data_source",
            resource_id=str(source_rec.id),
            details={"domain": domain, "source_type": source_type},
        )

        response: dict[str, Any] = {
            "source_id": source_rec.id,
            "name": source_rec.name,
            "domain": domain,
            "source_type": source_type,
            "has_credentials": True,
        }
        if fetch_now:
            dataset = self._sql.read_tabular(
                dsn=clean_dsn,
                source_name=source_rec.name,
                table_name=table_name,
                custom_sql=custom_sql,
            )
            self._repo.save_staging_dataset(tenant_id, source_rec.id, dataset)
            proposal = self._mapper.propose_mapping(
                dataset, domain=domain, source_id=source_rec.id
            )
            self._repo.save_mapping_proposal(tenant_id, source_rec.id, proposal)
            preliminary = self._validator.validate(
                dataset, domain=domain, mapping=None, source_id=source_rec.id
            )
            self._repo.save_quality_report(tenant_id, source_rec.id, preliminary)
            response["mapping_proposal"] = proposal.model_dump(mode="json")
            response["preliminary_quality"] = preliminary.model_dump(mode="json")
        return response

    def get_mapping_proposal(self, tenant_id: int, source_id: int) -> MappingProposal | None:
        return self._repo.load_mapping_proposal(tenant_id, source_id)

    def confirm_mapping_and_validate(
        self,
        tenant_id: int,
        user_id: int | None,
        *,
        source_id: int,
        confirmation: MappingConfirmationRequest,
    ) -> dict[str, Any]:
        """Guarda mapeo versionado, valida calidad/cuadre y persiste registros seudonimizados."""
        source = self._repo.get_data_source(tenant_id, source_id)
        if source is None:
            raise LookupError("Fuente de datos no encontrada para este tenant.")
        dataset = self._repo.load_staging_dataset(tenant_id, source_id)
        if dataset is None:
            raise LookupError("No hay datos en espera para validar en esta fuente.")

        draft_mapping = build_confirmed_mapping(
            confirmation,
            tenant_id=tenant_id,
            source_id=source_id,
        )
        saved_mapping = self._repo.save_mapping_spec(tenant_id, user_id, draft_mapping)
        report = self._validator.validate(
            dataset,
            domain=confirmation.domain,
            mapping=saved_mapping,
            source_id=source_id,
        )
        self._repo.save_quality_report(tenant_id, source_id, report)

        persisted_count = 0
        if report.status != "blocked":
            canonical_rows = _transform_to_canonical(
                tenant_id=tenant_id,
                domain=confirmation.domain,
                dataset=dataset,
                mapping=saved_mapping,
            )
            persisted_count = self._repo.replace_canonical_records(
                tenant_id, source_id, confirmation.domain, canonical_rows
            )

        self._repo.add_audit_log(
            tenant_id=tenant_id,
            user_id=user_id,
            action="mapping_confirmed",
            resource_type="mapping_spec",
            resource_id=f"{source_id}:v{saved_mapping.version}",
            details={
                "quality_status": report.status,
                "quality_score": report.score,
                "persisted_rows": persisted_count,
            },
        )
        return {
            "mapping_spec": saved_mapping.model_dump(mode="json"),
            "quality_report": report.model_dump(mode="json"),
            "persisted_rows": persisted_count,
        }

    def get_quality_report(self, tenant_id: int, source_id: int) -> DataQualityReport | None:
        return self._repo.get_latest_quality_report(tenant_id, source_id)


def _transform_to_canonical(
    *,
    tenant_id: int,
    domain: DomainKind,
    dataset: TabularDataset,
    mapping: MappingSpec,
) -> list[tuple[str | None, dict[str, Any]]]:
    col_map = mapping.column_map()
    pii_fields = {
        canon
        for canon in col_map.values()
        if (spec := get_field_spec(domain, canon)) is not None and spec.pii
    }
    period_field = "fecha_corte" if domain == "talento_humano" else "fecha"
    result: list[tuple[str | None, dict[str, Any]]] = []

    for row in dataset.rows:
        canonical_payload: dict[str, Any] = {}
        for src_col, canon_col in col_map.items():
            val = row.get(src_col)
            if canon_col in pii_fields and canon_col in ("empleado_id", "tercero_id"):
                val = pseudonymize_identifier(tenant_id, val)
            canonical_payload[canon_col] = val

        dt = parse_date_safe(canonical_payload.get(period_field))
        period = dt.strftime("%Y-%m") if dt is not None else None
        result.append((period, canonical_payload))
    return result
