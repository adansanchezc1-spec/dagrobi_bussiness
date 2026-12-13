"""Ficha técnica declarativa del cliente (ClientSpec) y manifiesto YAML adaptable."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src.bi_empresarial.domain.ports import DomainKind, ProfileKind

CompanySize = Literal["micro", "pequena", "pyme", "mediana", "grande"]
SourceKind = Literal["csv", "xlsx", "postgres", "mysql"]
PeriodicityKind = Literal["mensual", "trimestral", "anual"]
_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$")


def _normalize_domain_alias(raw: str) -> DomainKind:
    cleaned = str(raw or "").strip().lower()
    if cleaned in ("rrhh", "talento_humano", "hr"):
        return "talento_humano"
    if cleaned in ("finanzas", "contabilidad"):
        return cleaned  # type: ignore[return-value]
    raise ValueError(f"Dominio no soportado: '{raw}'.")


class BrandingConfig(BaseModel):
    """Identidad visual adaptable por cliente (logo y color principal)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    logo: str | None = Field(default=None, max_length=240)
    color_principal: str = "#0B6B4F"

    @field_validator("color_principal")
    @classmethod
    def _validate_hex_color(cls, value: str) -> str:
        if not _HEX_COLOR_RE.match(value):
            raise ValueError("color_principal debe tener formato hexadecimal #RRGGBB.")
        return value.upper()


class PrivacyConfig(BaseModel):
    """Políticas de privacidad por diseño (Regla 6 y Ley 1581/2012)."""

    model_config = ConfigDict(extra="forbid")

    rrhh_agregado_minimo_n: int = Field(default=5, ge=5, le=100)
    modelos_predictivos_rrhh: bool = False
    base_legal_rrhh: str | None = Field(default=None, max_length=400)
    autorizacion_cliente_rrhh: bool = False

    @model_validator(mode="after")
    def _validate_predictive_authorization(self) -> PrivacyConfig:
        if self.modelos_predictivos_rrhh:
            if not (self.base_legal_rrhh and self.base_legal_rrhh.strip()):
                raise ValueError(
                    "Activar modelos_predictivos_rrhh exige documentar base_legal_rrhh."
                )
            if not self.autorizacion_cliente_rrhh:
                raise ValueError(
                    "Activar modelos_predictivos_rrhh exige autorizacion_cliente_rrhh=True."
                )
        return self


class TenantLimitsConfig(BaseModel):
    """Límites operativos y de consumo FinOps por cliente."""

    model_config = ConfigDict(extra="forbid")

    usuarios: int = Field(default=5, ge=1, le=500)
    consultas_agente_mes: int = Field(default=300, ge=0, le=100_000)


class DataSourceDeclaration(BaseModel):
    """Declaración de una fuente de datos asociada a un dominio de negocio."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    source_type: SourceKind
    domain: DomainKind
    description: str = Field(default="", max_length=240)
    archivo: str | None = Field(default=None, max_length=240)


class ClientSpec(BaseModel):
    """Especificación versionada de configuración BI por cliente (declarativa, sin código)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    version: int = Field(default=1, ge=1)
    tenant_id: int = Field(gt=0)
    tenant_slug: str | None = Field(default=None, max_length=64)
    company_name: str = Field(min_length=2, max_length=180)
    sector: str = Field(min_length=2, max_length=80)
    company_size: CompanySize = "mediana"
    country: str = Field(default="CO", min_length=2, max_length=4)
    areas: list[DomainKind] = Field(min_length=1, max_length=3)
    perfil: ProfileKind = "gerencia"
    objectives: list[str] = Field(default_factory=list, max_length=15)
    priority_kpis: list[str] = Field(default_factory=list, max_length=25)
    periodicidad: PeriodicityKind = "mensual"
    ano_fiscal_inicio: int = Field(default=1, ge=1, le=12)
    data_sources: list[DataSourceDeclaration] = Field(default_factory=list, max_length=20)
    currency: Literal["COP", "USD"] = "COP"
    llm_enabled: bool = True
    min_aggregation_n: int = Field(default=5, ge=5, le=100)
    privacidad: PrivacyConfig = Field(default_factory=PrivacyConfig)
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    limites: TenantLimitsConfig = Field(default_factory=TenantLimitsConfig)

    @field_validator("areas")
    @classmethod
    def _dedup_areas(cls, value: list[DomainKind]) -> list[DomainKind]:
        seen: list[DomainKind] = []
        for item in value:
            if item not in seen:
                seen.append(item)
        return seen

    @field_validator("objectives", "priority_kpis")
    @classmethod
    def _clean_items(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item and item.strip()]
        return list(dict.fromkeys(cleaned))

    @model_validator(mode="after")
    def _sync_privacy_floor(self) -> ClientSpec:
        floor = max(self.min_aggregation_n, self.privacidad.rrhh_agregado_minimo_n)
        if floor < 5:
            raise ValueError("min_aggregation_n debe ser >= 5 por privacidad (Ley 1581/2012).")
        object.__setattr__(self, "min_aggregation_n", floor)
        return self

    def compute_hash(self) -> str:
        """Retorna hash SHA-256 determinista del contenido de la ficha técnica."""
        canonical_json = json.dumps(
            self.model_dump(mode="json"),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()


class ClientSpecInput(BaseModel):
    """Payload de entrada desde UI/API para crear o versionar una ClientSpec."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    tenant_slug: str | None = Field(default=None, max_length=64)
    company_name: str = Field(min_length=2, max_length=180)
    sector: str = Field(min_length=2, max_length=80)
    company_size: CompanySize = "mediana"
    country: str = Field(default="CO", min_length=2, max_length=4)
    areas: list[DomainKind] = Field(min_length=1, max_length=3)
    perfil: ProfileKind = "gerencia"
    objectives: list[str] = Field(default_factory=list, max_length=15)
    priority_kpis: list[str] = Field(default_factory=list, max_length=25)
    periodicidad: PeriodicityKind = "mensual"
    ano_fiscal_inicio: int = Field(default=1, ge=1, le=12)
    data_sources: list[DataSourceDeclaration] = Field(default_factory=list, max_length=20)
    currency: Literal["COP", "USD"] = "COP"
    llm_enabled: bool = True
    min_aggregation_n: int = Field(default=5, ge=5, le=100)
    privacidad: PrivacyConfig = Field(default_factory=PrivacyConfig)
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    limites: TenantLimitsConfig = Field(default_factory=TenantLimitsConfig)


class _EmpresaYaml(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombre: str = Field(min_length=2, max_length=180)
    sector: str = Field(min_length=2, max_length=80)
    tamano: CompanySize = "pyme"
    moneda: Literal["COP", "USD"] = "COP"
    pais: str = Field(default="CO", min_length=2, max_length=4)


class _FuenteYaml(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    tipo: SourceKind
    dominio: str
    archivo: str | None = Field(default=None, max_length=240)
    nombre: str | None = Field(default=None, max_length=120)


class TenantManifest(BaseModel):
    """Manifiesto YAML adaptable para aprovisionamiento declarativo de nuevos clientes."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    version: int = Field(default=1, ge=1)
    tenant: str = Field(min_length=3, max_length=64)
    empresa: _EmpresaYaml
    areas: list[str] = Field(min_length=1, max_length=3)
    perfil: ProfileKind = "gerencia"
    objetivos: list[str] = Field(default_factory=list, max_length=15)
    kpis_prioritarios: list[str] = Field(default_factory=list, max_length=25)
    periodicidad: PeriodicityKind = "mensual"
    ano_fiscal_inicio: int = Field(default=1, ge=1, le=12)
    fuentes: list[_FuenteYaml] = Field(default_factory=list, max_length=20)
    privacidad: PrivacyConfig = Field(default_factory=PrivacyConfig)
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    limites: TenantLimitsConfig = Field(default_factory=TenantLimitsConfig)
    llm_enabled: bool = True

    @field_validator("tenant")
    @classmethod
    def _validate_slug(cls, value: str) -> str:
        slug = value.strip().lower()
        if not _SLUG_RE.match(slug):
            raise ValueError(
                "tenant debe ser un slug DNS válido en minúsculas (a-z, 0-9, guiones)."
            )
        return slug

    def to_client_spec_input(self) -> ClientSpecInput:
        """Convierte el manifiesto YAML en ClientSpecInput normalizado."""
        normalized_areas = [_normalize_domain_alias(area) for area in self.areas]
        sources = [
            DataSourceDeclaration(
                name=f.nombre or f.archivo or f"{f.dominio}_{f.tipo}",
                source_type=f.tipo,
                domain=_normalize_domain_alias(f.dominio),
                archivo=f.archivo,
            )
            for f in self.fuentes
        ]
        return ClientSpecInput(
            tenant_slug=self.tenant,
            company_name=self.empresa.nombre,
            sector=self.empresa.sector,
            company_size=self.empresa.tamano,
            country=self.empresa.pais,
            areas=normalized_areas,
            perfil=self.perfil,
            objectives=self.objetivos,
            priority_kpis=self.kpis_prioritarios,
            periodicidad=self.periodicidad,
            ano_fiscal_inicio=self.ano_fiscal_inicio,
            data_sources=sources,
            currency=self.empresa.moneda,
            llm_enabled=self.llm_enabled,
            min_aggregation_n=self.privacidad.rrhh_agregado_minimo_n,
            privacidad=self.privacidad,
            branding=self.branding,
            limites=self.limites,
        )


def parse_tenant_manifest_yaml(raw_yaml: str | dict[str, Any]) -> TenantManifest:
    """Parsea y valida un manifiesto YAML de cliente con Pydantic v2."""
    data = yaml.safe_load(raw_yaml) if isinstance(raw_yaml, str) else raw_yaml
    if not isinstance(data, dict):
        raise ValueError("El manifiesto YAML debe representar un objeto clave-valor.")
    return TenantManifest.model_validate(data)
