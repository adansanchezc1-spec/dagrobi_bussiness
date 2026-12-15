"""Ficha técnica declarativa del cliente (ClientSpec) y manifiesto YAML adaptable."""

from __future__ import annotations

import base64
import binascii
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
PlatformStage = Literal["abstract", "bi", "data_science", "full"]
ThemeMode = Literal["light", "dark", "auto"]
_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$")
_MODULE_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,47}$")
_DATA_URI_RE = re.compile(
    r"^data:image/(png|jpeg|jpg|webp|svg\+xml);base64,([A-Za-z0-9+/=]+)$"
)
_SVG_DANGEROUS_RE = re.compile(
    r"<script|javascript:|onload=|onerror=|<!ENTITY", re.IGNORECASE
)
_SAFE_LOGO_MIME: dict[str, str] = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}
_MAX_INLINE_LOGO_BYTES = 250 * 1024


def encode_safe_logo_data_uri(filename: str, raw_bytes: bytes) -> str:
    """Valida y codifica un logo subido por el cliente en un data URI seguro (anti-XSS)."""
    lower = filename.strip().lower()
    ext = ""
    for candidate in _SAFE_LOGO_MIME:
        if lower.endswith(candidate):
            ext = candidate
            break
    if not ext:
        raise ValueError("Formato de logo no soportado. Usa PNG, JPG, WEBP o SVG.")
    if not raw_bytes:
        raise ValueError("El archivo de logo está vacío.")
    if len(raw_bytes) > _MAX_INLINE_LOGO_BYTES:
        raise ValueError("El logo supera el límite permitido de 250 KiB.")
    if ext == ".svg":
        decoded_svg = raw_bytes.decode("utf-8", errors="replace")
        if _SVG_DANGEROUS_RE.search(decoded_svg):
            raise ValueError("SVG rechazado por contener script o entidad peligrosa.")
    mime = _SAFE_LOGO_MIME[ext]
    b64 = base64.b64encode(raw_bytes).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _normalize_domain_alias(raw: str) -> DomainKind:
    cleaned = str(raw or "").strip().lower()
    if cleaned in ("rrhh", "talento_humano", "hr"):
        return "talento_humano"
    if cleaned in ("finanzas", "contabilidad"):
        return cleaned  # type: ignore[return-value]
    raise ValueError(f"Dominio no soportado: '{raw}'.")


class BrandingConfig(BaseModel):
    """Identidad visual adaptable por cliente (nombre de app, eslogan, logo y paleta)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    app_title: str | None = Field(default=None, max_length=120)
    tagline: str | None = Field(default=None, max_length=200)
    logo: str | None = Field(default=None, max_length=240)
    logo_data_uri: str | None = Field(default=None, max_length=350_000)
    color_principal: str = "#0B6B4F"
    color_secundario: str = "#0F172A"
    color_fondo: str = "#F8FAFC"
    theme_mode: ThemeMode = "light"

    @field_validator("color_principal", "color_secundario", "color_fondo")
    @classmethod
    def _validate_hex_color(cls, value: str) -> str:
        if not _HEX_COLOR_RE.match(value):
            raise ValueError("Los colores de identidad deben tener formato hexadecimal #RRGGBB.")
        return value.upper()

    @field_validator("logo_data_uri")
    @classmethod
    def _validate_logo_data_uri(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        match = _DATA_URI_RE.match(value)
        if not match:
            raise ValueError(
                "logo_data_uri debe ser un data URI base64 válido (png, jpeg, webp o svg+xml)."
            )
        img_type, b64_payload = match.group(1), match.group(2)
        try:
            raw = base64.b64decode(b64_payload, validate=True)
        except (binascii.Error, ValueError) as err:
            raise ValueError("logo_data_uri contiene base64 inválido.") from err
        if len(raw) > _MAX_INLINE_LOGO_BYTES:
            raise ValueError("logo_data_uri excede el límite de 250 KiB.")
        if img_type == "svg+xml":
            svg_txt = raw.decode("utf-8", errors="replace")
            if _SVG_DANGEROUS_RE.search(svg_txt):
                raise ValueError("SVG en logo_data_uri rechazado por contenido peligroso.")
        return value


class CustomModuleSpec(BaseModel):
    """Módulo libre definido por el usuario para arrancar como app abstracta."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: str = Field(min_length=2, max_length=48)
    title: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=240)
    enabled: bool = True

    @field_validator("slug")
    @classmethod
    def _validate_module_slug(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not _MODULE_SLUG_RE.match(cleaned):
            raise ValueError("slug de módulo debe contener solo a-z, 0-9, '-' o '_'.")
        return cleaned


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
    platform_stage: PlatformStage = "abstract"
    enabled_modules: list[str] = Field(
        default_factory=lambda: ["identity", "data_studio", "bi_dashboards", "data_science_lab"],
        max_length=20,
    )
    custom_modules: list[CustomModuleSpec] = Field(default_factory=list, max_length=12)
    areas: list[DomainKind] = Field(default_factory=list, max_length=3)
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
    platform_stage: PlatformStage = "abstract"
    enabled_modules: list[str] = Field(
        default_factory=lambda: ["identity", "data_studio", "bi_dashboards", "data_science_lab"],
        max_length=20,
    )
    custom_modules: list[CustomModuleSpec] = Field(default_factory=list, max_length=12)
    areas: list[DomainKind] = Field(default_factory=list, max_length=3)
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
    platform_stage: PlatformStage = "bi"
    enabled_modules: list[str] = Field(
        default_factory=lambda: ["identity", "data_studio", "bi_dashboards", "data_science_lab"],
        max_length=20,
    )
    custom_modules: list[CustomModuleSpec] = Field(default_factory=list, max_length=12)
    areas: list[str] = Field(default_factory=list, max_length=3)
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
            platform_stage=self.platform_stage,
            enabled_modules=self.enabled_modules,
            custom_modules=self.custom_modules,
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
