"""Repositorios de persistencia para BI Empresarial (SQLAlchemy con RLS + InMemory)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.mapping import MappingProposal, MappingSpec
from src.bi_empresarial.domain.ports import DomainKind, TabularDataset
from src.bi_empresarial.domain.quality import DataQualityReport


@dataclass(frozen=True)
class DataSourceRecord:
    """Metadatos seguros de una fuente de datos registrada (nunca expone DSN)."""

    id: int
    tenant_id: int
    name: str
    source_type: str
    domain: DomainKind
    config: dict[str, Any]
    has_credentials: bool = False


class BiRepositoryProtocol(Protocol):
    """Puerto de persistencia multi-tenant para fichas, fuentes, mapeos y calidad."""

    def save_client_spec(
        self, tenant_id: int, user_id: int | None, spec: ClientSpec
    ) -> ClientSpec: ...

    def get_latest_client_spec(self, tenant_id: int) -> ClientSpec | None: ...

    def create_data_source(
        self,
        *,
        tenant_id: int,
        name: str,
        source_type: str,
        domain: DomainKind,
        encrypted_dsn: str | None,
        config: dict[str, Any],
    ) -> DataSourceRecord: ...

    def list_data_sources(self, tenant_id: int) -> list[DataSourceRecord]: ...

    def get_data_source(self, tenant_id: int, source_id: int) -> DataSourceRecord | None: ...

    def get_encrypted_dsn(self, tenant_id: int, source_id: int) -> str | None: ...

    def save_staging_dataset(
        self, tenant_id: int, source_id: int, dataset: TabularDataset
    ) -> None: ...

    def load_staging_dataset(self, tenant_id: int, source_id: int) -> TabularDataset | None: ...

    def save_mapping_proposal(
        self, tenant_id: int, source_id: int, proposal: MappingProposal
    ) -> None: ...

    def load_mapping_proposal(self, tenant_id: int, source_id: int) -> MappingProposal | None: ...

    def save_mapping_spec(
        self, tenant_id: int, user_id: int | None, mapping: MappingSpec
    ) -> MappingSpec: ...

    def get_latest_mapping_spec(self, tenant_id: int, source_id: int) -> MappingSpec | None: ...

    def save_quality_report(
        self, tenant_id: int, source_id: int, report: DataQualityReport
    ) -> DataQualityReport: ...

    def get_latest_quality_report(
        self, tenant_id: int, source_id: int
    ) -> DataQualityReport | None: ...

    def replace_canonical_records(
        self,
        tenant_id: int,
        source_id: int,
        domain: DomainKind,
        records: list[tuple[str | None, dict[str, Any]]],
    ) -> int: ...

    def list_canonical_records(
        self,
        tenant_id: int,
        *,
        domain: DomainKind | None = None,
    ) -> list[tuple[str, str | None, dict[str, Any]]]: ...

    def add_audit_log(
        self,
        *,
        tenant_id: int,
        user_id: int | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict[str, Any],
    ) -> None: ...


class InMemoryBiRepository:
    """Repositorio en memoria particionado por tenant_id (pruebas y modo sin BD)."""

    def __init__(self) -> None:
        self._specs: dict[int, list[ClientSpec]] = {}
        self._sources: dict[tuple[int, int], DataSourceRecord] = {}
        self._dsns: dict[tuple[int, int], str | None] = {}
        self._stagings: dict[tuple[int, int], TabularDataset] = {}
        self._proposals: dict[tuple[int, int], MappingProposal] = {}
        self._mappings: dict[tuple[int, int], list[MappingSpec]] = {}
        self._reports: dict[tuple[int, int], list[DataQualityReport]] = {}
        self._canonical: dict[tuple[int, int], list[tuple[str | None, dict[str, Any]]]] = {}
        self._audit: list[dict[str, Any]] = []
        self._next_source_id = 1

    def save_client_spec(
        self, tenant_id: int, user_id: int | None, spec: ClientSpec
    ) -> ClientSpec:
        del user_id
        history = self._specs.setdefault(tenant_id, [])
        next_ver = (history[-1].version + 1) if history else 1
        versioned = spec.model_copy(update={"tenant_id": tenant_id, "version": next_ver})
        history.append(versioned)
        return versioned

    def get_latest_client_spec(self, tenant_id: int) -> ClientSpec | None:
        history = self._specs.get(tenant_id, [])
        return history[-1] if history else None

    def create_data_source(
        self,
        *,
        tenant_id: int,
        name: str,
        source_type: str,
        domain: DomainKind,
        encrypted_dsn: str | None,
        config: dict[str, Any],
    ) -> DataSourceRecord:
        sid = self._next_source_id
        self._next_source_id += 1
        rec = DataSourceRecord(
            id=sid,
            tenant_id=tenant_id,
            name=name,
            source_type=source_type,
            domain=domain,
            config=dict(config),
            has_credentials=bool(encrypted_dsn),
        )
        self._sources[(tenant_id, sid)] = rec
        self._dsns[(tenant_id, sid)] = encrypted_dsn
        return rec

    def list_data_sources(self, tenant_id: int) -> list[DataSourceRecord]:
        return [rec for (tid, _), rec in self._sources.items() if tid == tenant_id]

    def get_data_source(self, tenant_id: int, source_id: int) -> DataSourceRecord | None:
        return self._sources.get((tenant_id, source_id))

    def get_encrypted_dsn(self, tenant_id: int, source_id: int) -> str | None:
        return self._dsns.get((tenant_id, source_id))

    def save_staging_dataset(
        self, tenant_id: int, source_id: int, dataset: TabularDataset
    ) -> None:
        self._stagings[(tenant_id, source_id)] = dataset

    def load_staging_dataset(self, tenant_id: int, source_id: int) -> TabularDataset | None:
        return self._stagings.get((tenant_id, source_id))

    def save_mapping_proposal(
        self, tenant_id: int, source_id: int, proposal: MappingProposal
    ) -> None:
        self._proposals[(tenant_id, source_id)] = proposal

    def load_mapping_proposal(self, tenant_id: int, source_id: int) -> MappingProposal | None:
        return self._proposals.get((tenant_id, source_id))

    def save_mapping_spec(
        self, tenant_id: int, user_id: int | None, mapping: MappingSpec
    ) -> MappingSpec:
        del user_id
        history = self._mappings.setdefault((tenant_id, mapping.source_id), [])
        next_ver = (history[-1].version + 1) if history else 1
        versioned = mapping.model_copy(update={"tenant_id": tenant_id, "version": next_ver})
        history.append(versioned)
        return versioned

    def get_latest_mapping_spec(self, tenant_id: int, source_id: int) -> MappingSpec | None:
        history = self._mappings.get((tenant_id, source_id), [])
        return history[-1] if history else None

    def save_quality_report(
        self, tenant_id: int, source_id: int, report: DataQualityReport
    ) -> DataQualityReport:
        self._reports.setdefault((tenant_id, source_id), []).append(report)
        return report

    def get_latest_quality_report(
        self, tenant_id: int, source_id: int
    ) -> DataQualityReport | None:
        history = self._reports.get((tenant_id, source_id), [])
        return history[-1] if history else None

    def replace_canonical_records(
        self,
        tenant_id: int,
        source_id: int,
        domain: DomainKind,
        records: list[tuple[str | None, dict[str, Any]]],
    ) -> int:
        self._canonical[(tenant_id, source_id)] = [(domain, p, r) for p, r in records]
        return len(records)

    def list_canonical_records(
        self,
        tenant_id: int,
        *,
        domain: DomainKind | None = None,
    ) -> list[tuple[str, str | None, dict[str, Any]]]:
        out: list[tuple[str, str | None, dict[str, Any]]] = []
        for (tid, _sid), items in self._canonical.items():
            if tid != tenant_id:
                continue
            for dom, period, payload in items:
                if domain is None or dom == domain:
                    out.append((dom, period, payload))
        return out

    def get_canonical_records(
        self, tenant_id: int, source_id: int
    ) -> list[tuple[str | None, dict[str, Any]]]:
        return [
            (period, payload)
            for _dom, period, payload in self._canonical.get((tenant_id, source_id), [])
        ]

    def add_audit_log(
        self,
        *,
        tenant_id: int,
        user_id: int | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict[str, Any],
    ) -> None:
        self._audit.append(
            {
                "tenant_id": tenant_id,
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "details": details,
            }
        )


class SqlAlchemyBiRepository:
    """Repositorio PostgreSQL sobre sesión RLS ya acotada al tenant activo."""

    def __init__(self, session: Any) -> None:
        self._session = session

    def save_client_spec(
        self, tenant_id: int, user_id: int | None, spec: ClientSpec
    ) -> ClientSpec:
        from sqlalchemy import func, select

        from src.bi_empresarial.adapters.models import BiClientSpec

        max_ver = (
            self._session.scalar(
                select(func.coalesce(func.max(BiClientSpec.version), 0)).where(
                    BiClientSpec.tenant_id == tenant_id
                )
            )
            or 0
        )
        versioned = spec.model_copy(update={"tenant_id": tenant_id, "version": int(max_ver) + 1})
        row = BiClientSpec(
            tenant_id=tenant_id,
            version=versioned.version,
            spec_hash=versioned.compute_hash(),
            payload=versioned.model_dump(mode="json"),
            created_by=user_id,
        )
        self._session.add(row)
        self._session.flush()
        return versioned

    def get_latest_client_spec(self, tenant_id: int) -> ClientSpec | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiClientSpec

        row = self._session.scalar(
            select(BiClientSpec)
            .where(BiClientSpec.tenant_id == tenant_id)
            .order_by(BiClientSpec.version.desc())
            .limit(1)
        )
        return ClientSpec.model_validate(row.payload) if row is not None else None

    def create_data_source(
        self,
        *,
        tenant_id: int,
        name: str,
        source_type: str,
        domain: DomainKind,
        encrypted_dsn: str | None,
        config: dict[str, Any],
    ) -> DataSourceRecord:
        from src.bi_empresarial.adapters.models import BiDataSource

        row = BiDataSource(
            tenant_id=tenant_id,
            name=name,
            source_type=source_type,
            domain=domain,
            encrypted_dsn=encrypted_dsn,
            config=dict(config),
        )
        self._session.add(row)
        self._session.flush()
        return DataSourceRecord(
            id=row.id,
            tenant_id=row.tenant_id,
            name=row.name,
            source_type=row.source_type,
            domain=row.domain,  # type: ignore[arg-type]
            config=dict(row.config or {}),
            has_credentials=bool(row.encrypted_dsn),
        )

    def list_data_sources(self, tenant_id: int) -> list[DataSourceRecord]:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiDataSource

        rows = self._session.scalars(
            select(BiDataSource)
            .where(BiDataSource.tenant_id == tenant_id)
            .order_by(BiDataSource.id.desc())
        ).all()
        return [
            DataSourceRecord(
                id=row.id,
                tenant_id=row.tenant_id,
                name=row.name,
                source_type=row.source_type,
                domain=row.domain,  # type: ignore[arg-type]
                config=dict(row.config or {}),
                has_credentials=bool(row.encrypted_dsn),
            )
            for row in rows
        ]

    def get_data_source(self, tenant_id: int, source_id: int) -> DataSourceRecord | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiDataSource

        row = self._session.scalar(
            select(BiDataSource).where(
                BiDataSource.tenant_id == tenant_id,
                BiDataSource.id == source_id,
            )
        )
        if row is None:
            return None
        return DataSourceRecord(
            id=row.id,
            tenant_id=row.tenant_id,
            name=row.name,
            source_type=row.source_type,
            domain=row.domain,  # type: ignore[arg-type]
            config=dict(row.config or {}),
            has_credentials=bool(row.encrypted_dsn),
        )

    def get_encrypted_dsn(self, tenant_id: int, source_id: int) -> str | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiDataSource

        return self._session.scalar(
            select(BiDataSource.encrypted_dsn).where(
                BiDataSource.tenant_id == tenant_id,
                BiDataSource.id == source_id,
            )
        )

    def save_staging_dataset(
        self, tenant_id: int, source_id: int, dataset: TabularDataset
    ) -> None:
        from sqlalchemy import delete

        from src.bi_empresarial.adapters.models import BiSourceStaging

        self._session.execute(
            delete(BiSourceStaging).where(
                BiSourceStaging.tenant_id == tenant_id,
                BiSourceStaging.source_id == source_id,
            )
        )
        self._session.add(
            BiSourceStaging(
                tenant_id=tenant_id,
                source_id=source_id,
                columns=list(dataset.columns),
                rows=dataset.rows,
                formula_cells_flagged=dataset.formula_cells_flagged,
            )
        )
        self._session.flush()

    def load_staging_dataset(self, tenant_id: int, source_id: int) -> TabularDataset | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiSourceStaging

        src = self.get_data_source(tenant_id, source_id)
        stg = self._session.scalar(
            select(BiSourceStaging)
            .where(
                BiSourceStaging.tenant_id == tenant_id,
                BiSourceStaging.source_id == source_id,
            )
            .order_by(BiSourceStaging.id.desc())
            .limit(1)
        )
        if src is None or stg is None:
            return None
        return TabularDataset(
            columns=tuple(stg.columns),
            rows=list(stg.rows),
            source_name=src.name,
            source_format=src.source_type,  # type: ignore[arg-type]
            formula_cells_flagged=int(stg.formula_cells_flagged or 0),
        )

    def save_mapping_proposal(
        self, tenant_id: int, source_id: int, proposal: MappingProposal
    ) -> None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiDataSource

        row = self._session.scalar(
            select(BiDataSource).where(
                BiDataSource.tenant_id == tenant_id,
                BiDataSource.id == source_id,
            )
        )
        if row is not None:
            cfg = dict(row.config or {})
            cfg["latest_proposal"] = proposal.model_dump(mode="json")
            row.config = cfg
            self._session.flush()

    def load_mapping_proposal(self, tenant_id: int, source_id: int) -> MappingProposal | None:
        src = self.get_data_source(tenant_id, source_id)
        if src is None:
            return None
        raw = src.config.get("latest_proposal")
        return MappingProposal.model_validate(raw) if raw else None

    def save_mapping_spec(
        self, tenant_id: int, user_id: int | None, mapping: MappingSpec
    ) -> MappingSpec:
        from sqlalchemy import func, select

        from src.bi_empresarial.adapters.models import BiMappingSpec

        max_ver = (
            self._session.scalar(
                select(func.coalesce(func.max(BiMappingSpec.version), 0)).where(
                    BiMappingSpec.tenant_id == tenant_id,
                    BiMappingSpec.source_id == mapping.source_id,
                )
            )
            or 0
        )
        versioned = mapping.model_copy(update={"tenant_id": tenant_id, "version": int(max_ver) + 1})
        self._session.add(
            BiMappingSpec(
                tenant_id=tenant_id,
                source_id=versioned.source_id,
                domain=versioned.domain,
                version=versioned.version,
                mapping_hash=versioned.compute_hash(),
                payload=versioned.model_dump(mode="json"),
                confirmed_by=user_id,
            )
        )
        self._session.flush()
        return versioned

    def get_latest_mapping_spec(self, tenant_id: int, source_id: int) -> MappingSpec | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiMappingSpec

        row = self._session.scalar(
            select(BiMappingSpec)
            .where(
                BiMappingSpec.tenant_id == tenant_id,
                BiMappingSpec.source_id == source_id,
            )
            .order_by(BiMappingSpec.version.desc())
            .limit(1)
        )
        return MappingSpec.model_validate(row.payload) if row is not None else None

    def save_quality_report(
        self, tenant_id: int, source_id: int, report: DataQualityReport
    ) -> DataQualityReport:
        from src.bi_empresarial.adapters.models import BiQualityReport

        self._session.add(
            BiQualityReport(
                tenant_id=tenant_id,
                source_id=source_id,
                mapping_version=report.mapping_version,
                score=report.score,
                status=report.status,
                payload=report.model_dump(mode="json"),
            )
        )
        self._session.flush()
        return report

    def get_latest_quality_report(
        self, tenant_id: int, source_id: int
    ) -> DataQualityReport | None:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiQualityReport

        row = self._session.scalar(
            select(BiQualityReport)
            .where(
                BiQualityReport.tenant_id == tenant_id,
                BiQualityReport.source_id == source_id,
            )
            .order_by(BiQualityReport.id.desc())
            .limit(1)
        )
        return DataQualityReport.model_validate(row.payload) if row is not None else None

    def replace_canonical_records(
        self,
        tenant_id: int,
        source_id: int,
        domain: DomainKind,
        records: list[tuple[str | None, dict[str, Any]]],
    ) -> int:
        from sqlalchemy import delete

        from src.bi_empresarial.adapters.models import BiCanonicalRecord

        self._session.execute(
            delete(BiCanonicalRecord).where(
                BiCanonicalRecord.tenant_id == tenant_id,
                BiCanonicalRecord.source_id == source_id,
            )
        )
        for period, payload in records:
            self._session.add(
                BiCanonicalRecord(
                    tenant_id=tenant_id,
                    source_id=source_id,
                    domain=domain,
                    period=period,
                    payload=payload,
                )
            )
        self._session.flush()
        return len(records)

    def list_canonical_records(
        self,
        tenant_id: int,
        *,
        domain: DomainKind | None = None,
    ) -> list[tuple[str, str | None, dict[str, Any]]]:
        from sqlalchemy import select

        from src.bi_empresarial.adapters.models import BiCanonicalRecord

        stmt = select(BiCanonicalRecord).where(BiCanonicalRecord.tenant_id == tenant_id)
        if domain is not None:
            stmt = stmt.where(BiCanonicalRecord.domain == domain)
        rows = self._session.scalars(stmt).all()
        return [(row.domain, row.period, dict(row.payload)) for row in rows]

    def add_audit_log(
        self,
        *,
        tenant_id: int,
        user_id: int | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict[str, Any],
    ) -> None:
        from src.bi_empresarial.adapters.models import BiAuditLog

        self._session.add(
            BiAuditLog(
                tenant_id=tenant_id,
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details,
            )
        )
        self._session.flush()
