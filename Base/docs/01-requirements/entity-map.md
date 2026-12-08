# Mapa Maestro de Entidades y Modelo Relacional / Dimensional · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT`  
**Skill Activa**: `01-requirements` & `02-architecture`  
**Estándar**: DAMA-DMBOK 2 (Cap. 5: Data Modeling & Design) · IEEE 830 · Decreto 2650 (PUC Colombia / NIIF PyMEs)  

---

## 1. Arquitectura de Datos en Cuatro Dominios Separados

Siguiendo el principio de **Separación de Responsabilidades (SoC)** y **Gobernanza DAMA-DMBOK 2**, el modelo de datos de DagroBI (`v3.2.0`) se divide en **cuatro dominios físicos y lógicos** claramente delimitados:

1. **Dominio Transaccional de Identidad y Acceso IA (`PostgreSQL 16 / Cloud SQL · schema identity` + `_ACTIVE_LICENSES`)**: Gestiona empresas registradas, hashes de contraseñas PBKDF2 (`600k` iteraciones), tokens consumibles de verificación de correo y sesiones activas de demostración/administrador de `DataMaster-AI`.
2. **Dominio Transaccional CRM, Finanzas y Contabilidad por Partida Doble (`PostgreSQL 16 / Cloud SQL · schema finance`, migración `0006_clients_finance_accounting`)**: **10 tablas relacionales**, **2 Constraint Triggers diferidos de Partida Doble** (`fn_enforce_balanced_journal`) y **4 vistas financieras analíticas** bajo el Plan Único de Cuentas **PUC Colombia** (`NUMERIC(18,2)` exacto).
3. **Dominio Operativo y Caché Compartido (`PostgreSQL · schema analytics` + `Redis 7 L2`)**: Bitácora operativa de cargas (`source_runs`, `source_records`) y capa de aceleración multinivel `SharedCache` (`L1` + `Redis 7` comprimido `zlib` con namespaces `dagrobi:v3:*`).
4. **Dominio Analítico Dimensional Lakehouse (`Databricks Unity Catalog · agro_lakehouse.gold_star`)**: Esquema en estrella certificado con **2.842.625 registros** distribuidos en 5 tablas de hechos, 4 dimensiones conformadas, 2 vistas analíticas Gold y 1 tabla de auditoría de gobernanza.

---

## 2. Diagrama Entidad-Relación (ERD) — Dominio de Identidad, DataOps y Licenciamiento

```mermaid
erDiagram
    IDENTITY_COMPANIES ||--o{ IDENTITY_EMAIL_VERIFICATION_TOKENS : "posee_tokens"
    IDENTITY_COMPANIES ||--o| AGENT_CORPORATE_LICENSES : "activa_licencia_IA"
    ANALYTICS_SOURCE_RUNS ||--o{ ANALYTICS_SOURCE_RECORDS : "produce_registros"
    REFERENCE_IMPORT_RUNS ||--o{ REFERENCE_STAR_TABLES : "carga_snapshot"

    IDENTITY_COMPANIES {
        int id PK "Identificador unico de empresa"
        string legal_name "Razon social corporativa (2-160 chars)"
        string corporate_email "Correo corporativo unico en minusculas (UK)"
        string password_hash "Hash PBKDF2-HMAC-SHA256 con sal"
        float monthly_volume_tons "Volumen mensual operado (Ton)"
        string operation_type "comercializador o agroindustria o gremio"
        boolean email_verified "Estado de confirmacion SMTP"
        datetime created_at "Fecha de registro UTC"
        datetime verified_at "Fecha de confirmacion UTC"
    }

    IDENTITY_EMAIL_VERIFICATION_TOKENS {
        int id PK "Identificador del token"
        int company_id FK "Referencia a identity.companies"
        string token_hash "SHA-256 del token de un solo uso (UK)"
        datetime expires_at "Vencimiento (created_at + 24h)"
        datetime consumed_at "Marca temporal de consumo"
        datetime created_at "Fecha de emision UTC"
    }

    AGENT_CORPORATE_LICENSES {
        string transaction_id PK "ADMIN-FULL-ACCESS o sesion demo"
        string company_key FK "ID o correo de la empresa autenticada"
        string mode "admin o demo"
        string status "active o demo"
        string role "administrator o demo_user"
        string product "Agente Analitico Autonomo DataMaster-AI"
        string company_name "DagroBI Administrador o empresa"
        string company_nit "NIT empresarial (901.452.880-1)"
        string billing_email "Correo corporativo"
        string activated_at "Marca temporal UTC de activacion"
    }

    ANALYTICS_SOURCE_RUNS {
        int id PK "ID de corrida DataOps"
        string source_id "sipsa_precios o sipsa_abastecimientos o sipsa_insumos o ideam_precipitacion"
        string status "running o complete o failed"
        string bronze_path "Ruta inmutable del snapshot en data/bronze"
        string sha256_checksum "Firma criptografica SHA-256 del archivo crudo"
        int row_count "Total de registros validados"
        string max_period "Watermark o periodo maximo observado"
        datetime extracted_at "Inicio de extraccion UTC"
        string error_detail "Traza de error si status es failed"
    }

    ANALYTICS_SOURCE_RECORDS {
        bigint id PK "ID interno del registro"
        int run_id FK "Referencia a analytics.source_runs"
        string source_id "Identificador de la fuente oficial"
        string record_key "Llave logica determinista anti-duplicados (UK)"
        string period "Periodo normalizado (YYYY o YYYY-MM)"
        jsonb payload "Atributos curados y tipados en Silver/Gold"
        boolean is_imputed "Bandera de transparencia de imputacion"
    }

    REFERENCE_IMPORT_RUNS {
        int id PK "ID de importacion de almacen de referencia"
        string status "running o complete o failed"
        datetime imported_at "Fecha de sincronizacion local"
    }

    REFERENCE_STAR_TABLES {
        string table_name PK "Nombre de tabla en esquema reference"
        bigint row_count "Filas disponibles localmente"
    }
```

---

## 2.5 Diagrama Entidad-Relación (ERD) — Dominio CRM, Finanzas y Contabilidad PUC (`PostgreSQL · schema finance`)

Introducido en la migración Alembic **`0006_clients_finance_accounting.py`** (`v3.1.0` / `v3.2.0`), soporta PostgreSQL 16 local y **Google Cloud SQL** con integridad contable ACID (`fn_enforce_balanced_journal` + triggers diferidos `DEFERRABLE INITIALLY DEFERRED`):

```mermaid
erDiagram
    IDENTITY_COMPANIES ||--o| FINANCE_CLIENTS : "vincula_cuenta_web"
    FINANCE_CLIENTS ||--o{ FINANCE_SERVICE_REQUESTS : "origina_leads"
    FINANCE_CLIENTS ||--o{ FINANCE_CONTRACTS : "suscribe_contratos"
    FINANCE_CLIENTS ||--o{ FINANCE_INVOICES : "recibe_facturas"
    FINANCE_CONTRACTS ||--o{ FINANCE_INVOICES : "factura_ciclo"
    FINANCE_INVOICES ||--|{ FINANCE_INVOICE_LINES : "contiene_lineas"
    FINANCE_INVOICES ||--o{ FINANCE_PAYMENTS : "aplica_recaudos"
    FINANCE_CHART_OF_ACCOUNTS ||--o{ FINANCE_CHART_OF_ACCOUNTS : "jerarquia_PUC"
    FINANCE_CHART_OF_ACCOUNTS ||--o{ FINANCE_EXPENSES : "clasifica_gasto"
    FINANCE_CHART_OF_ACCOUNTS ||--o{ FINANCE_JOURNAL_ENTRY_LINES : "imputa_cuenta"
    FINANCE_JOURNAL_ENTRIES ||--|{ FINANCE_JOURNAL_ENTRY_LINES : "partida_doble_ACID"

    FINANCE_CLIENTS {
        int id PK "ID interno del cliente B2B"
        int company_id FK "Opcional a identity.companies (UK)"
        string nit UK "NIT limpio sin puntos ni guion"
        string dv "Digito verificacion DIAN modulo-11"
        string legal_name "Razon social cliente B2B"
        string person_type "juridica o natural"
        string tax_regime "responsable_iva o no_responsable_iva o exterior"
        string ciiu_code "Codigo actividad economica CIIU"
        string billing_email "Correo de facturacion electronica"
        string divipola_code "Codigo municipio DIVIPOLA (5 digitos)"
        int payment_terms_days "Plazo de pago (default 30 dias)"
        decimal credit_limit_cop "Cupo de credito NUMERIC(18,2)"
        string status "activo o inactivo"
    }

    FINANCE_SERVICE_REQUESTS {
        int id PK "ID de solicitud comercial"
        string reference_code UK "Radicado DBI-REQ-XXXXXXXX"
        int client_id FK "Vinculo opcional a finance.clients"
        string contact_name "Nombre y cargo del solicitante"
        string company_name "Empresa solicitante"
        string email "Correo corporativo"
        string phone_whatsapp "Telefono / WhatsApp"
        string service_code "diagnostico_b2b, demo_suite, datamaster_ai, S01..S05"
        decimal monthly_volume_tons "Volumen mensual estimado (Ton)"
        string source_channel "web_landing o whatsapp o social"
        string status "nuevo, contactado, cotizado, ganado, descartado"
    }

    FINANCE_CONTRACTS {
        int id PK "ID de contrato B2B"
        int client_id FK "Referencia a finance.clients"
        string contract_code UK "Codigo unico de contrato"
        string service_line "SaaS, DataMaster-AI o Consultoria S1-S5"
        string billing_cycle "mensual, trimestral o anual"
        decimal monthly_value_cop "Valor mensual NUMERIC(18,2) >= 0"
        date start_date "Fecha inicio vigencia"
        date end_date "Fecha fin vigencia (opcional)"
        string status "activo, pausado o finalizado"
    }

    FINANCE_CHART_OF_ACCOUNTS {
        string code PK "Codigo PUC Colombia (36 cuentas semilla Decreto 2650)"
        string name "Nombre de cuenta contable"
        string account_class "ACTIVO, PASIVO, PATRIMONIO, INGRESO, GASTO, COSTO"
        string nature "DEBIT o CREDIT"
        string parent_code FK "Cuenta padre jerarquica"
        boolean is_active "Estado de habilitacion"
    }

    FINANCE_INVOICES {
        int id PK "ID de factura"
        string invoice_number UK "Consecutivo de factura DIAN"
        string cufe UK "Codigo Unico de Factura Electronica"
        int client_id FK "Cliente facturado"
        int contract_id FK "Contrato origen (opcional)"
        date issue_date "Fecha emision"
        date due_date "Fecha vencimiento"
        decimal subtotal_cop "Subtotal NUMERIC(18,2)"
        decimal iva_rate "Tarifa IVA (0.1900 o 0.0000)"
        decimal iva_amount_cop "IVA generado NUMERIC(18,2)"
        decimal retefuente_cop "Anticipo Retefuente NUMERIC(18,2)"
        decimal reteica_cop "Anticipo ReteICA NUMERIC(18,2)"
        decimal total_cop "Neto por cobrar NUMERIC(18,2)"
        decimal balance_due_cop "Saldo pendiente en cartera"
        string status "emitida, parcial, pagada o anulada"
    }

    FINANCE_INVOICE_LINES {
        int id PK "ID de linea"
        int invoice_id FK "Referencia a finance.invoices"
        string service_code "Codigo de linea de servicio"
        string description "Concepto facturado"
        decimal quantity "Cantidad NUMERIC(12,2) > 0"
        decimal unit_price_cop "Precio unitario NUMERIC(18,2)"
        decimal line_total_cop "Total linea NUMERIC(18,2)"
    }

    FINANCE_PAYMENTS {
        int id PK "ID de recaudo"
        int invoice_id FK "Factura abonada"
        date payment_date "Fecha del recaudo"
        decimal amount_cop "Monto recaudado NUMERIC(18,2) > 0"
        string payment_method "transferencia, pse, tarjeta"
        string bank_reference "Referencia bancaria"
        boolean reconciled "Conciliado en bancos"
    }

    FINANCE_EXPENSES {
        int id PK "ID de gasto operativo / FinOps"
        string vendor_nit "NIT del proveedor (GCP, Databricks, etc.)"
        string vendor_name "Nombre del proveedor"
        string puc_code FK "Cuenta PUC de gasto (51xxxx / 61xxxx)"
        string category "cloud_finops, nomina, mercadeo, legal"
        date expense_date "Fecha de causacion"
        decimal subtotal_cop "Subtotal gasto"
        decimal iva_amount_cop "IVA descontable"
        decimal withholding_cop "Retefuente por pagar"
        decimal total_cop "Neto a pagar NUMERIC(18,2)"
        string payment_status "pagado o pendiente"
    }

    FINANCE_JOURNAL_ENTRIES {
        int id PK "ID de asiento contable"
        string entry_number UK "Consecutivo JE-YYYYMM-XXXXXX"
        date entry_date "Fecha contable"
        string period_yyyymm "Periodo contable YYYYMM"
        string description "Concepto del comprobante"
        string source_type "invoice, payment, expense o manual"
        int source_id "ID del documento origen"
        string status "posted (validado por trigger diferido)"
    }

    FINANCE_JOURNAL_ENTRY_LINES {
        int id PK "ID de movimiento contable"
        int entry_id FK "Asiento padre"
        string puc_code FK "Cuenta PUC imputada"
        decimal debit_cop "Debito NUMERIC(18,2)"
        decimal credit_cop "Credito NUMERIC(18,2)"
        string cost_center "Centro de costos (opcional)"
        string memo "Detalle de la linea"
    }
```

**Vistas Financieras SQL Certificadas en `schema finance`**:
- `finance.vw_trial_balance`: Balance de prueba por `period_yyyymm`, cuenta PUC, débitos, créditos y saldo neto según naturaleza (`DEBIT`/`CREDIT`).
- `finance.vw_income_statement`: Estado de resultados (`ingresos_cop`, `costos_cop`, `gastos_cop`, `utilidad_neta_cop`) por período.
- `finance.vw_cash_flow_monthly`: Flujo de caja mensual (`recaudos_cop`, `egresos_cop`, `flujo_neto_cop`).
- `finance.vw_accounts_receivable_aging`: Edades de cartera con *aging buckets* (`corriente`, `1_30_dias`, `31_60_dias`, `61_90_dias`, `mas_90_dias`).

---

## 3. Diagrama Entidad-Relación (ERD) — Esquema Estrella Lakehouse (`agro_lakehouse.gold_star`)

Este modelo dimensional gobierna los **2.842.625 registros certificados** en Databricks SQL (`dbc-3f97d9a3-1cce.cloud.databricks.com`, SQL Warehouse `34dd3bbc3113d516`):

```mermaid
erDiagram
    DIM_TIEMPO ||--o{ FACT_ABASTECIMIENTO : "anio_mes_periodo"
    DIM_GEOGRAFIA_DIVIPOLA ||--o{ FACT_ABASTECIMIENTO : "cod_mun_origen"
    
    DIM_TIEMPO ||--o{ FACT_MERCADEO_PRECIOS : "anio_mes_fecha"
    DIM_GEOGRAFIA_DIVIPOLA ||--o{ FACT_MERCADEO_PRECIOS : "territorio_plaza"

    DIM_TIEMPO ||--o{ FACT_PRODUCCION_EVA : "anio_agricola"
    DIM_GEOGRAFIA_DIVIPOLA ||--o{ FACT_PRODUCCION_EVA : "cod_mun_divipola"

    DIM_TIEMPO ||--o{ FACT_CLIMA_MUNICIPAL : "anio_mes"
    DIM_GEOGRAFIA_DIVIPOLA ||--o{ FACT_CLIMA_MUNICIPAL : "cod_mun_divipola"

    DIM_TIEMPO ||--o{ FACT_PRECIOS_INSUMOS : "anio_mes"
    DIM_GEOGRAFIA_DIVIPOLA ||--o{ FACT_PRECIOS_INSUMOS : "cod_mun_divipola"
    DIM_ICA_PRODUCTO_INSUMO ||--o{ FACT_PRECIOS_INSUMOS : "insumo_registro_ica"
    DIM_ICA_EMPRESA ||--o{ DIM_ICA_PRODUCTO_INSUMO : "id_empresa_titular"

    FACT_PRODUCCION_EVA ||--|| VW_PRODUCCION_Y_CLIMA_MUNICIPAL : "join_DIVIPOLA_anio"
    FACT_CLIMA_MUNICIPAL ||--o{ VW_PRODUCCION_Y_CLIMA_MUNICIPAL : "agregacion_anual_mm"
    DIM_ICA_PRODUCTO_INSUMO ||--|| VW_DIRECTORIO_B2B_INSUMOS_ICA : "proyeccion_B2B"
    DIM_ICA_EMPRESA ||--o{ VW_DIRECTORIO_B2B_INSUMOS_ICA : "titular_fabricante"

    DIM_GEOGRAFIA_DIVIPOLA {
        string cod_depto "Codigo departamento DANE (2 digitos: 05 a 99)"
        string departamento "Nombre oficial entre los 33 departamentos"
        string cod_municipio PK "Codigo municipio DIVIPOLA (5 digitos: 1.104 mpios)"
        string municipio "Nombre oficial del municipio"
        float latitud "Coordenada geodesica para calculo Haversine"
        float longitud "Coordenada geodesica para calculo Haversine"
    }

    DIM_TIEMPO {
        int id_tiempo PK "96 periodos mensuales certificados"
        int anio "Anio calendario (2018-2026)"
        int mes "Mes numerico (1-12)"
        string periodo "Formato ISO YYYY-MM"
        int trimestre "Trimestre (1-4)"
        int semestre "Semestre agricola A o B (1-2)"
    }

    DIM_ICA_EMPRESA {
        int id_empresa PK "2.542 empresas registradas ante el ICA"
        string nit_empresa "NIT o identificador tributario"
        string razon_social "Nombre legal del fabricante o importador"
        string tipo_empresa "Productor o Importador o Comercializador"
    }

    DIM_ICA_PRODUCTO_INSUMO {
        int id_producto_insumo PK "10.108 agroinsumos certificados ICA"
        string registro_ica "Numero de registro oficial ICA"
        string nombre_comercial "Nombre comercial del insumo"
        string ingrediente_activo "Composicion quimica o biologica"
        string categoria_insumo "Fertilizante o Plaguicida o Bioinsumo o Enmienda"
        int id_empresa FK "Referencia a dim_ica_empresa"
    }

    FACT_PRECIOS_INSUMOS {
        bigint id_hecho_insumo PK "1.334.701 registros de precios de insumos"
        string periodo "Periodo YYYY-MM"
        string cod_depto "Codigo departamento DIVIPOLA (2 digitos)"
        string cod_municipio FK "Codigo municipio DIVIPOLA (5 digitos)"
        string nombre_insumo "Insumo agropecuario o factor de produccion"
        string grupo_insumo "Categoria SIPSA-I"
        string presentacion "Unidad y empaque comercial"
        float precio_promedio "Precio observado en COP"
        boolean precio_is_imputed "Bandera de imputacion controlada"
    }

    FACT_ABASTECIMIENTO {
        bigint id_hecho_abasto PK "1.073.168 registros de flujos Origen-Destino"
        string periodo "Periodo YYYY-MM"
        string cod_depto_origen "Departamento origen DIVIPOLA"
        string cod_mun_origen FK "Municipio despensa origen DIVIPOLA"
        string municipio_origen "Nombre del municipio de origen"
        string central_mayorista_destino "Plaza o central mayorista receptora"
        string grupo_alimento "Grupo agroalimentario SIPSA-A"
        string alimento "Producto agricola comercializado"
        float cantidad_kg "Volumen fisico ingresado en kilogramos"
        float cantidad_ton "Volumen fisico ingresado en toneladas"
    }

    FACT_MERCADEO_PRECIOS {
        bigint id_hecho_precio PK "274.683 registros de precios mayoristas"
        string periodo "Periodo YYYY-MM o fecha de corte"
        string ciudad_plaza "Ciudad y central mayorista (35+ plazas)"
        string grupo_cultivo "Grupo agricola SIPSA-P"
        string producto "Cultivo o alimento comercializado"
        float precio_kg_cop "Precio mayorista promedio en COP por kg"
        float variacion_pct "Variacion porcentual inter-periodo"
        boolean precio_is_imputed "Bandera MICE o PCHIP de imputacion"
    }

    FACT_PRODUCCION_EVA {
        bigint id_hecho_eva PK "109.878 registros de produccion municipal"
        int anio "Anio agricola EVA"
        string cod_depto "Departamento DIVIPOLA (2 digitos)"
        string departamento "Nombre del departamento"
        string cod_municipio FK "Municipio DIVIPOLA (5 digitos)"
        string municipio "Nombre del municipio productor"
        string grupo_cultivo "Grupo agronomico UPRA"
        string cultivo "Cultivo especifico"
        float area_sembrada_ha "Area sembrada en hectareas (Ha)"
        float area_cosechada_ha "Area cosechada en hectareas (Ha)"
        float produccion_ton "Produccion fisica obtenida (Toneladas)"
        float rendimiento_ton_ha "Productividad fisica (Ton por Ha)"
    }

    FACT_CLIMA_MUNICIPAL {
        bigint id_hecho_clima PK "15.150 registros hidroclimaticos"
        int anio "Anio de observacion"
        int mes "Mes de observacion"
        string cod_depto "Departamento DIVIPOLA"
        string cod_municipio FK "Municipio homologado DIVIPOLA"
        float precipitacion_mm "Precipitacion mensual acumulada (mm)"
        float spi_3 "Indice Estandarizado de Precipitacion SPI-3"
    }

    VW_PRODUCCION_Y_CLIMA_MUNICIPAL {
        int anio "Anio agricola"
        string departamento "Departamento DIVIPOLA"
        string municipio "Municipio DIVIPOLA"
        string cultivo "Cultivo EVA"
        float produccion_anual_ton "Produccion fisica anual (Ton)"
        float precipitacion_anual_mm "Precipitacion anual acumulada (mm)"
    }

    VW_DIRECTORIO_B2B_INSUMOS_ICA {
        string registro_ica "Registro oficial ICA"
        string nombre_producto "Nombre comercial del insumo"
        string tipo_insumo "Categoria tecnica"
        string empresa_titular "Razon social titular en dim_ica_empresa"
    }
```

---

## 4. Catálogo de Entidades y Trazabilidad hacia Casos de Uso y Tableros

| Entidad / Tabla | Esquema / Ubicación | Atributos Clave | Relaciones Principales | Casos de Uso Asociados | Tableros / Endpoints Consumidores |
|---|---|---|---|---|---|
| **`Company`** | `identity.companies` (PostgreSQL) | `id`, `legal_name`, `corporate_email`, `password_hash`, `monthly_volume_tons`, `operation_type`, `email_verified` | `1:N` con `EmailVerificationToken`; `1:1` con `AgentLicense` | `UC-002`, `UC-003`, `UC-004`, `UC-009` | `/api/v1/auth/register`, `/login`, `/me` |
| **`EmailVerificationToken`** | `identity.email_verification_tokens` | `id`, `company_id`, `token_hash`, `expires_at`, `consumed_at` | `N:1` con `Company` | `UC-002`, `UC-003` | `/api/v1/auth/verify` |
| **`fact_produccion_eva`** | `agro_lakehouse.gold_star` (109.878 filas) | `anio`, `cod_depto`, `cod_municipio`, `cultivo`, `area_cosechada_ha`, `produccion_ton`, `rendimiento_ton_ha` | `N:1` con `dim_geografia_divipola` y `dim_tiempo` | `UC-006`, `UC-008`, `UC-010`, `UC-012` | Tableros **D1**, **D2**, **OLAP** y `DataMaster-AI` |
| **`fact_abastecimiento`** | `agro_lakehouse.gold_star` (1.073.168 filas) | `periodo`, `cod_mun_origen`, `central_mayorista_destino`, `alimento`, `cantidad_kg`, `cantidad_ton` | `N:1` con `dim_geografia_divipola` y `dim_tiempo` | `UC-006`, `UC-008`, `UC-010`, `UC-012` | Tablero **D3** (Sankey O-D), **OLAP** y `DataMaster-AI` |
| **`fact_mercadeo_precios`** | `agro_lakehouse.gold_star` (274.683 filas) | `periodo`, `ciudad_plaza`, `producto`, `precio_kg_cop`, `variacion_pct`, `precio_is_imputed` | `N:1` con `dim_geografia_divipola` y `dim_tiempo` | `UC-006`, `UC-007`, `UC-008`, `UC-010` | Tableros **D4** (Arbitraje), **D8** (Pronóstico ML) y `DataMaster-AI` |
| **`fact_clima_municipal`** | `agro_lakehouse.gold_star` (15.150 filas) | `anio`, `mes`, `cod_municipio`, `precipitacion_mm`, `spi_3` | `N:1` con `dim_geografia_divipola` y `dim_tiempo` | `UC-006`, `UC-008`, `UC-010` | Tablero **D5** (Riesgo Climático SPI-3) y `DataMaster-AI` |
| **`fact_precios_insumos`** | `agro_lakehouse.gold_star` (1.334.701 filas) | `periodo`, `cod_municipio`, `nombre_insumo`, `grupo_insumo`, `presentacion`, `precio_promedio` | `N:1` con `dim_geografia_divipola` y `dim_ica_producto_insumo` | `UC-006`, `UC-008`, `UC-010` | Tablero **D6** (Insumos y TOT), **OLAP** y `DataMaster-AI` |
| **`vw_produccion_y_clima_municipal`** | `agro_lakehouse.gold_star` (109.878 filas) | `anio`, `departamento`, `municipio`, `cultivo`, `produccion_anual_ton`, `precipitacion_anual_mm` | Vista integrada `fact_produccion_eva` $\bowtie$ `fact_clima_municipal` | `UC-006`, `UC-010`, `UC-012` | Tablero **D7**, `/api/v1/dashboards/databricks/produccion-clima` |
| **`dim_ica_producto_insumo` & `dim_ica_empresa`** | `agro_lakehouse.gold_star` (10.108 + 2.542 filas) | `registro_ica`, `nombre_comercial`, `ingrediente_activo`, `razon_social`, `nit_empresa` | `N:1` producto $\to$ empresa titular; consolidado en `vw_directorio_b2b_insumos_ica` | `UC-006`, `UC-008`, `UC-010` | Tablero **D6**, **OLAP** y consultas B2B en `DataMaster-AI` |
| **`dq_governance_audit_log`** | `agro_lakehouse.gold_star` (9 auditorías macro) | `table_name`, `audit_timestamp`, `completeness_pct`, `null_mechanism_rubin`, `quality_gate_status` | Audita todas las tablas del esquema estrella Gold | `UC-008`, `UC-011` | Gobernanza DAMA-DMBOK 2 y Auditoría ISO/IEC 25012 |
| **`Client` & `Contract`** | `finance.clients`, `finance.contracts` (PostgreSQL / Cloud SQL) | `nit`, `dv` (DIAN), `legal_name`, `tax_regime`, `contract_code`, `monthly_value_cop` | `1:1` opcional con `Company`; `1:N` con `Contract`, `Invoice` y `ServiceRequest` | `UC-013`, `UC-014` | `/api/v1/finance/clients`, `/contracts`, `/summary` |
| **`ServiceRequest`** | `finance.service_requests` (PostgreSQL / Cloud SQL) | `reference_code` (`DBI-REQ-*`), `contact_name`, `company_name`, `service_code`, `source_channel`, `status` | `N:1` opcional con `Client` | `UC-013` | `POST /api/v1/leads/request`, `GET /api/v1/finance/leads` |
| **`Invoice`, `Payment`, `Expense`** | `finance.invoices`, `invoice_lines`, `payments`, `expenses` | `invoice_number`, `cufe`, `subtotal_cop`, `iva_amount_cop`, `retefuente_cop`, `balance_due_cop`, `puc_code` | Generan automáticamente asientos en `JournalEntry` vía `AccountingFacade` | `UC-014` | `/api/v1/finance/invoices`, `/payments`, `/expenses` |
| **`ChartOfAccount` & `JournalEntry`** | `finance.chart_of_accounts`, `journal_entries`, `journal_entry_lines` | `code` (PUC), `account_class`, `nature`, `entry_number`, `period_yyyymm`, `debit_cop`, `credit_cop` | Trigger diferido `fn_enforce_balanced_journal()` + 4 vistas SQL financieras | `UC-014` | `/api/v1/finance/puc`, `/journal`, `/reports/{report_name}` |
