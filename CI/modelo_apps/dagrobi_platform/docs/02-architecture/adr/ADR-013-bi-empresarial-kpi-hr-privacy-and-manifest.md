# ADR-013: Motor Determinístico de KPIs, Privacidad RRHH, Manifiesto YAML y `bi-dash`

**Fecha**: 2026-12-13  
**Estado**: Aceptado  
**Fase PDCO**: `DEVELOPMENT → OPERATIONS`

## Contexto
La plataforma requiere evolucionar hacia un producto blanco y adaptable para cualquier empresa o dominio interno (**Finanzas**, **Contabilidad**, **Talento Humano**), eliminando acoplamientos agroindustriales heredados y garantizando:
1. Cifras determinísticas trazables (cero cálculo numérico generado por LLM).
2. Protección estricta de datos personales de Talento Humano (Ley 1581 de 2012).
3. Tablero ejecutable declarativamente mediante `DashboardSpec` sin generación de código.
4. Onboarding reproducible en un comando desde manifiesto YAML declarativo.

## Decisión
1. **Motor determinístico puro (`src/bi_empresarial/kpi_engine/`)**:
   - Catálogo versionado (`catalog/kpis_v1.yaml`) con 31 KPIs (17 Finanzas, 6 Contabilidad, 8 Talento Humano).
   - Todo cálculo retorna `KpiResult` con `formula`, `source`, `period`, `coverage_pct`, `n`, `status` (`calculable` | `no_calculable`) y `is_estimate` para estimaciones tributarias o de carga prestacional.
2. **Motor de Insights estadísticos (`src/bi_empresarial/insights/`)**:
   - Variaciones mediante verificación previa de supuestos (`Shapiro-Wilk` + `Levene` → `t-test` / `Welch` o `Mann-Whitney U`).
   - Anomalías mediante IQR + Z-score robusto (MAD) + `IsolationForest` cuando `n >= 12`.
   - Proyecciones `Ridge` comparadas explícitamente contra persistencia ingenua (*baseline*).
3. **Privacidad por diseño en Talento Humano y Modelo Opcional de Rotación**:
   - Agregación mínima obligatoria `n >= 5` en todo desglose de grupos pequeños.
   - Enmascaramiento por rol (`viewer` bloqueado en salarios, `gerencia`/`finanzas`/`analista` sin cuartiles detallados por área, `rrhh`/`owner` con control total y auditoría obligatoria `BiAuditLog` sobre `/api/v1/bi/hr/*`).
   - `insights/turnover_model.py` apagado por defecto; exige `modelos_predictivos_rrhh=true`, `base_legal_rrhh` y `autorizacion_cliente_rrhh=true`, prohíbe atributos sensibles (`genero`, `edad`, `etnia`, `empleado_id`, etc.) y entrega solo riesgo calibrado agregado por grupo con validación temporal cronológica.
4. **Renderer Streamlit genérico (`bi-dash`) + Manifiesto YAML + CLI**:
   - `bi-dash` renderiza exclusivamente el JSON `DashboardSpec` entregado por `GET /api/v1/bi/dashboard/spec`, autenticado detrás de Nginx (`/bi/dash/` con `auth_request /_bi_auth`).
   - `TenantManifest` (`domain/client_spec.py`) y `scripts/new_tenant.py` permiten aprovisionar un cliente completo (ficha, branding, subdominio Nginx e ingesta inicial) en un solo comando.

## Consecuencias
- **Positivas**: Cero generación de código dinámico por IA; aislamiento tenant garantizado; auditoría completa en RRHH; portabilidad multi-cliente inmediata.
- **Trade-offs**: Cualquier KPI nuevo requiere función Python pura con test dorado y entrada explícita en `kpis_v1.yaml`.
