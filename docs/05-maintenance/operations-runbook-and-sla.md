# Manual de Operaciones (Runbook), Cloud SQL, Sizing 400 Usuarios, SLA y DRP · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `OPERATIONS`  
**Skill Activa**: `05-maintenance`  
**Estándares**: ISO/IEC 20000-1:2018 (ITIL v4) · SWEBOK v4 Cap. 5 & 6 (Maintenance & Configuration Management) · FinOps Framework  

---

## 1. Arquitectura de Despliegue y Topología de Contenedores (`v3.2.0`)

```mermaid
flowchart TD
    subgraph HOST ["Servidor de Despliegue / Host Docker (VM 4 vCPU · 8-16 GB RAM)"]
        ENV[".env (POSTGRES_PASSWORD, JWT_SECRET_KEY, DATABRICKS_TOKEN, REDIS_URL, SMTP, GA4, WHATSAPP, GCP Cloud SQL)"]

        subgraph COMPOSE ["Stack Docker Compose Unificado (docker-compose.yml · 5 Servicios)"]
            NGINX["web (Nginx 1.27 :8080 -> :80) · keepalive 128 · CSP Estricta"]
            FASTAPI["api (FastAPI · 4 Workers Uvicorn · 120 Tokens AnyIO) · SharedCache L1"]
            REDIS[("redis (Redis 7 Alpine :6379) · L2 Compartido · 512 MB allkeys-lru · zlib")]
            PG[("postgres (PostgreSQL 16-alpine :5432) · max_connections=300 · shared_buffers=256MB")]
            MAILPIT["mailpit v1.33.1 (127.0.0.1:8025 / :1025) · Captura SMTP Local"]
        end
    end

    subgraph CLOUD ["Servicios Cloud Productivos"]
        DBX["Databricks SQL Warehouse · dbc-3f97d9a3-1cce.cloud.databricks.com · Warehouse: 34dd3bbc3113d516 · agro_lakehouse.gold_star"]
        GCP["Google Cloud SQL PostgreSQL 16 (us-east1) via Cloud SQL Auth Proxy 2.14.1 (infra/docker-compose.gcp.yml · mTLS + PITR)"]
    end

    ENV -.->|"Inyeccion de Entorno"| FASTAPI & PG
    NGINX -->|"depende de api healthy (keepalive 128)"| FASTAPI
    FASTAPI -->|"depende de postgres y redis healthy"| PG & REDIS
    FASTAPI -.->|"Override Produccion GCP mTLS"| GCP
    FASTAPI -->|"SMTP :1025 / :587 (no-reply@dagrobi.co)"| MAILPIT
    FASTAPI -->|"HTTPS :443 (Thrift / REST · 64 sockets keep-alive)"| DBX
```

---

## 2. Procedimiento Estándar de Despliegue (SOP-OPS-01)

### 2.1 Preparación de Variables de Entorno (`.env`)
1. Copiar `.env.example` a `.env` en `C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp\.env`.
2. Configurar obligatoriamente:
   - **Base de Datos y Concurrencia**: `POSTGRES_DB=agrostats`, `POSTGRES_USER=agrostats`, `POSTGRES_PASSWORD=<clave fuerte>`, `UVICORN_WORKERS=4`, `API_THREADPOOL_TOKENS=120`, `DB_POOL_SIZE=20`, `DB_MAX_OVERFLOW=30`.
   - **Caché Multinivel Redis 7**: `REDIS_URL=redis://redis:6379/0`, `DATABRICKS_CACHE_TTL_SECONDS=300`, `CACHE_L1_MAX_ENTRIES=128`, `CACHE_L1_CAP_SECONDS=30`.
   - **Autenticación y Correo**: `JWT_SECRET_KEY=<secreto >= 32 bytes>`, `JWT_TTL_MINUTES=60`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM=no-reply@dagrobi.co`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_STARTTLS`.
   - **Databricks Lakehouse Gold**: `DATABRICKS_SERVER_HOSTNAME=dbc-3f97d9a3-1cce.cloud.databricks.com`, `DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/34dd3bbc3113d516`, `DATABRICKS_WAREHOUSE_ID=34dd3bbc3113d516`, `DATABRICKS_CATALOG=agro_lakehouse`, `DATABRICKS_SCHEMA=gold_star`, `DATABRICKS_TOKEN=dapi...`.
   - **Analítica y Canal Comercial**: `GA4_MEASUREMENT_ID=G-...`, `DAGROBI_WHATSAPP_NUMBER=573...` (compatible con `QUANTIX_WHATSAPP_NUMBER`).

### 2.2 Arranque Local (Docker Compose Unificado)
```powershell
# 1. Validar sintaxis de la topología Docker Compose (archivo en raíz)
docker compose --env-file .env -f docker-compose.yml config

# 2. Construir imágenes y levantar los 5 servicios (postgres, redis, mailpit, api, web)
docker compose --env-file .env -f docker-compose.yml up -d --build --remove-orphans

# 3. Verificar salud de la API, PostgreSQL y Redis L2
curl http://localhost:8080/api/v1/health/live
curl http://localhost:8080/api/v1/health/ready
# Esperado: {"status":"ready","database":"connected","cache":"redis-l2+memory-l1","schema_version":"3.0.0"}
```

### 2.3 Despliegue en Producción con Google Cloud SQL PostgreSQL 16 (SOP-OPS-GCP)
1. Aprovisionar la instancia gestionada en región **`us-east1`** (menor latencia hacia Colombia) con backups diarios y **PITR** (*Point-in-Time Recovery*):
   ```powershell
   gcloud auth login
   .\infra\gcp\setup_cloud_sql.ps1 -ProjectId "dagrobi-colombia-prod" -Region "us-east1" -InstanceName "dagrobi-pg-prod"
   ```
2. Verificar que la llave de Service Account (`roles/cloudsql.client`) se encuentre en `infra/gcp/secrets/cloudsql-sa.json` (excluida de Git) y completar `CLOUD_SQL_CONNECTION_NAME`, `CLOUD_SQL_DB`, `CLOUD_SQL_USER` y `CLOUD_SQL_PASSWORD` en `.env`.
3. Levantar el stack con el override mTLS de **Cloud SQL Auth Proxy v2.14.1**:
   ```powershell
   docker compose --env-file .env -f docker-compose.yml -f infra/docker-compose.gcp.yml up -d --build
   ```
4. Al arrancar, `api` ejecuta `alembic upgrade head` (creando los esquemas `identity`, `analytics` y `finance` con 10 tablas, triggers de Partida Doble y 4 vistas SQL). Sembrar idempotentemente las 36 cuentas del **PUC Colombia**:
   ```powershell
   # Opción A: vía API Admin JWT -> POST /api/v1/finance/puc/seed
   # Opción B: directamente en contenedor
   docker compose exec api python -c "from src.dataops.storage.database import SessionLocal; from src.finance.seed_puc import seed_puc_accounts; s = SessionLocal(); print('Cuentas PUC:', seed_puc_accounts(s)); s.commit()"
   ```

### 2.4 Huella Medida (`docker stats`) y Dimensionamiento Cloud para 400 Usuarios Concurrentes

Consumo real verificado tras ráfagas Locust de 400 usuarios concurrentes:
- `api` (4 workers Uvicorn + caché caliente): `~831 MiB` (picos `~1.6–2.0 GiB` con `D6` + `D8` ML).
- `postgres` (PostgreSQL 16): `~346 MiB` · `redis` (Redis 7 Alpine): hasta `512 MiB` (`allkeys-lru`) · `web` (Nginx): `~15 MiB`.
- **Total estable**: `~1.46 GiB` (picos hasta `~3.5–4.5 GiB` en concurrencia sostenida).

| Perfil Cloud (400 Usuarios Concurrentes) | Especificación Recomendada | Referencia de Proveedor / Costo Estimado |
|---|---|---|
| **Mejor Relación Costo / Rendimiento** | `4 vCPU · 8–16 GB RAM · 160 GB NVMe` + Redis `512 MB` | Hetzner Cloud `CPX31` (~\$15–\$16 USD/mes) o `CCX23` dedicado (~\$28–\$30 USD/mes) |
| **Ecosistema GCP (`docker-compose.gcp.yml`)** | Compute `e2-standard-4` / `c3-standard-4` + Cloud SQL PG 16 (`db-custom-2-7680`) + Memorystore Redis (`1 GB`) | Integración nativa mTLS Auth Proxy + PITR en `us-east1` |
| **DigitalOcean / AWS** | Droplet `4 vCPU / 8 GB RAM` (~\$48 USD/mes) o EC2 `t3.large`/`c6i.xlarge` + RDS PostgreSQL | Despliegue estándar multi-AZ |
| **Databricks SQL Warehouse** | `2X-Small` o `X-Small` Serverless con autoscaling (`1–2` clústeres) | `SharedCache` absorbe `> 95%` de consultas repetidas |

---

## 3. Respaldo, Restauración y Recuperación ante Desastres (DRP / Backup & Restore)

| Componente | Estrategia de Respaldo | Comando / Mecanismo Operativo | RPO (Pérdida Máx. Datos) | RTO (Tiempo Máx. Recuperación) |
|---|---|---|:---:|:---:|
| **PostgreSQL Local (`identity`, `analytics`, `finance`)** | Volcado lógico consistente (`pg_dump`) diario y antes de cada migración Alembic | `docker compose --env-file .env -f docker-compose.yml exec -T postgres pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > dagrobi-backup-$(Get-Date -Format yyyyMMdd).sql` | $< 24\text{ horas}$ | $< 15\text{ minutos}$ |
| **Google Cloud SQL PostgreSQL 16 (Producción)** | Backups automatizados diarios (`03:00`) + *Point-in-Time Recovery (PITR)* con WAL continuo | Consola GCP Cloud SQL / `gcloud sql backups restore` + migración `infra/gcp/migrate_local_to_gcp.ps1` | $< 5\text{ minutos}$ (PITR) | $< 10\text{ minutos}$ |
| **Redis 7 L2 (`SharedCache`)** | Caché efímero reconstruible (`--save ""` sin persistencia en disco) | Reconstrucción automática por demanda (*single-flight*) desde Databricks Gold | N/A (datos derivados) | Inmediato (fallback `memory-l1`) |
| **Lakehouse (`agro_lakehouse.gold_star`)** | Tablas Delta Lake gestionadas en Databricks Unity Catalog con *Time Travel* | Versionado ACID Delta Lake (`DESCRIBE HISTORY agro_lakehouse.gold_star.<tabla>`) | $0\text{ bytes}$ (ACID Delta Lake) | Instantáneo (`RESTORE TABLE`) |

### Procedimiento de Restauración de PostgreSQL (SOP-OPS-02)
1. Levantar una instancia limpia de PostgreSQL 16 y aplicar el dump:
   ```powershell
   Get-Content .\dagrobi-backup.sql | docker compose --env-file .env -f docker-compose.yml exec -T postgres psql -U agrostats -d agrostats
   ```
2. Verificar la versión del esquema con `alembic current` (esperado: `0006_clients_finance_accounting`) y `alembic upgrade head`.
3. Comprobar integridad en `identity.companies`, `finance.clients`, `finance.journal_entries` y validar las 4 vistas financieras antes de habilitar tráfico en Nginx.

---

## 4. Acuerdos de Nivel de Servicio (SLA / SLO / SLI) y Gestión de Incidentes

### 4.1 Matriz de Indicadores de Nivel de Servicio (SLIs y SLOs)

| Indicador (SLI) | Objetivo de Nivel de Servicio (SLO) | Mecanismo de Monitoreo | Acción Automática o Manual ante Incumplimiento |
|---|---:|---|---|
| **Disponibilidad del Portal y API (`/health/ready`)** | $\ge 99.5\%$ mensual | Healthcheck Docker cada `15s` (PG + Redis) y Nginx `proxy_next_upstream` | `restart: unless-stopped` reinicia contenedor degradado; Nginx reintenta contra otro worker. |
| **Latencia API con Caché Caliente (`L1 + Redis L2`)** | $\text{P50} < 60\text{ ms}$ · Tableros `D1–D8` $< 300\text{ ms}$ | Telemetría FastAPI / Nginx / `locustfile.py` | Verificar `GET /api/v1/health/ready` (`cache: redis-l2+memory-l1`) y uso de memoria en `redis`. |
| **Latencia en *Cache Miss* hacia Databricks SQL** | $\text{P95} < 2.5\text{ s}$ (Warehouse caliente) / $< 15\text{ s}$ (Cold start) | `query_agrostats_db` (`timeout_seconds=30`, 64 sockets keep-alive) | Bloqueo *single-flight* evita estampidas; timeout retorna `HTTP 502` controlado sin bloquear workers. |
| **Integridad Contable (`schema finance`)** | $100\%$ asientos balanceados ($\sum D = \sum C$) | Triggers diferidos `trg_journal_entries_balanced` / `trg_journal_lines_balanced` | Motor PostgreSQL aborta automáticamente cualquier commit descuadrado. |

### 4.2 Flujo de Respuesta ante Incidentes Operativos

```mermaid
flowchart LR
    A["Deteccion de Alerta (/health/ready, HTTP 502/503 o Degradacion Latencia)"] --> B{"Clasificar Origen del Incidente"}
    
    B -->|"1. Caida de Redis L2"| C1["Accion Automatica: Circuit Breaker 15s activa fallback transparente a memory-l1"]
    C1 --> C2["Inspeccionar contenedor redis (redis-cli ping) y reiniciar servicio"]
    
    B -->|"2. Error Databricks SQL (HTTP 502 / Token expirado)"| D1["Verificar GET /dashboards/databricks/status, rotar DATABRICKS_TOKEN en .env y reiniciar api"]
    
    B -->|"3. Fallo Servidor SMTP (HTTP 503 en /auth/register)"| E1["Rollback automatico aplicado en BD · Verificar Mailpit o credenciales STARTTLS"]
    
    B -->|"4. Degradacion PostgreSQL / Cloud SQL (/health/ready = 503)"| F1["Inspeccionar pg_isready / logs de cloud-sql-proxy; restaurar PITR o ultimo pg_dump si aplica"]
```

---

## 5. Registro de Refactorización, Evolución Completada (`v3.0` → `v3.2.0`) y Hoja de Ruta (`v3.3.0`)

### 5.1 Historial de Reingeniería Completada (`2026-11-10` a `2026-12-02`)
1. **`v3.0.0` (`2026-11-10` – `2026-11-25`)**: Reingeniería modular B2B, integración Databricks SQL (`agro_lakehouse.gold_star`, 2,84M filas), Torneo ML `scikit-learn` (`D8`), Motor Estadístico Bifurcado + Simplex `HiGHS` (`DataMaster-AI`), matriz OLAP server-side y modelo operativo BPMN v4.
2. **`v3.0.1` – `v3.1.0` (`2026-12-01`)**: Evolución UX *Bone & Emerald Editorial v2* (Bento `3+2`, testimonios, modal comercial CRM conectado a `POST /api/v1/leads/request`, WhatsApp Business flotante, GA4 sin PII + CSP estricta) + **Módulo CRM, Finanzas y Contabilidad por Partida Doble PUC Colombia** (`src/finance/`, migración `0006`, 15 endpoints RBAC y kit **Google Cloud SQL PostgreSQL 16**).
3. **`v3.1.2` (`2026-12-02`)**: Hardening y pruebas de carga **Locust 2.47.0 a 400 usuarios concurrentes** (4 workers Uvicorn, `480` slots AnyIO, pool PostgreSQL `20+30`/worker, Nginx `keepalive 128`, caché HMAC efímero `PBKDF2`, consolidación de identidad **DagroBI**).
4. **`v3.2.0` (`2026-12-02`)**: **Saneamiento arquitectónico y purga total de código muerto (*Lava Flow*)** (`refactoring-log.md`), separación estricta Databricks vs. App consumidora Gold (eliminación de `worker`, ingesta local legacy, notebooks embebidos y dependencias pesadas) e incorporación del **Caché Compartido Multinivel `L1 + Redis 7 L2` comprimido (`src/api/cache.py`)**.

### 5.2 Hoja de Ruta de Evolución Controlada (`v3.3.0`)
| ID Mejora | Prioridad | Componente | Descripción Técnica de la Evolución |
|:---:|:---:|---|---|
| **EVO-01** | Alta | `src/api/routers/agent_router.py` | Migrar `_ACTIVE_LICENSES` en memoria a PostgreSQL (`identity.agent_licenses`) o Redis compartido para sincronizar sesiones demo/licenciadas entre los 4 workers Uvicorn. |
| **EVO-02** | Alta | `src/finance/` + Pasarela Pagos | Integrar pasarela de pagos real (Wompi / PSE / Stripe Colombia) para reemplazar el `HTTP 410 Gone` de `/api/v1/agent/activate` y disparar automáticamente `AccountingFacade.issue_invoice()` + `record_payment()`. |
| **EVO-03** | Media | `src/finance/` + DIAN | Conectar un proveedor tecnológico autorizado de facturación electrónica DIAN para timbrado XML/UBL 2.1 y generación automática del `cufe`. |
| **EVO-04** | Media | `infra/` | Añadir pipeline automatizado de GitHub Actions / GitLab CI ejecutando `ruff`, `mypy`, `pytest`, `docker compose config` y prueba de humo Locust en cada Pull Request. |
