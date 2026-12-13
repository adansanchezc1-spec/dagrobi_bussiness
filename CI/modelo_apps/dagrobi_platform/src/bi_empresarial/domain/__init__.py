"""Capa de dominio puro para BI Empresarial (contratos Pydantic e invariantes)."""

from src.bi_empresarial.domain.canonical import (
    CANONICAL_SCHEMAS,
    CanonicalFieldSpec,
    build_template_columns,
    build_template_example_row,
    check_k_anonymity,
    get_domain_fields,
    get_field_spec,
    verify_accounting_equation,
    verify_double_entry_balance,
)
from src.bi_empresarial.domain.client_spec import (
    ClientSpec,
    ClientSpecInput,
    DataSourceDeclaration,
)
from src.bi_empresarial.domain.mapping import (
    DEFAULT_MAPPING_THRESHOLD,
    ColumnMappingItem,
    MappingConfirmationItem,
    MappingConfirmationRequest,
    MappingProposal,
    MappingSpec,
)
from src.bi_empresarial.domain.ports import (
    MANAGEMENT_DISCLAIMER,
    DataSourcePort,
    DomainKind,
    LLMProviderPort,
    SecretCipherPort,
    TabularDataset,
)
from src.bi_empresarial.domain.quality import (
    AccountingCheckResult,
    ColumnProfile,
    DataQualityReport,
    QualityIssue,
)
from src.bi_empresarial.domain.tenancy import TenantContext, TenantIsolationError

__all__ = [
    "AccountingCheckResult",
    "CANONICAL_SCHEMAS",
    "CanonicalFieldSpec",
    "ClientSpec",
    "ClientSpecInput",
    "ColumnMappingItem",
    "ColumnProfile",
    "DEFAULT_MAPPING_THRESHOLD",
    "DataQualityReport",
    "DataSourceDeclaration",
    "DataSourcePort",
    "DomainKind",
    "LLMProviderPort",
    "MANAGEMENT_DISCLAIMER",
    "MappingConfirmationItem",
    "MappingConfirmationRequest",
    "MappingProposal",
    "MappingSpec",
    "QualityIssue",
    "SecretCipherPort",
    "TabularDataset",
    "TenantContext",
    "TenantIsolationError",
    "build_template_columns",
    "build_template_example_row",
    "check_k_anonymity",
    "get_domain_fields",
    "get_field_spec",
    "verify_accounting_equation",
    "verify_double_entry_balance",
]
