# Runbook de Operación, Onboarding y Despliegue — DagroBI

**Versión de plataforma**: `4.3.0` · **Fase PDCO**: `OPERATIONS`

## 1. Despliegue Local y Producción

1. **Variables obligatorias en `.env`**:
   - `JWT_SECRET_KEY`: secreto de ≥32 bytes.
   - `PLATFORM_ADMIN_EMAILS`: correos autorizados con rol `platform_admin`.
   - `BI_APP_DB_PASSWORD` y `BI_DATABASE_URL`: credenciales del rol restringido `bi_app` (`NOBYPASSRLS`, migración `0009`).
   - `BI_SECRETS_KEY`: clave Fernet base64 de 32 bytes (`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`).
   - `BI_PII_HMAC_KEY`: secreto ≥32 bytes para seudonimización HMAC de PII en RRHH (Ley 1581/2012).
2. **Arranque local completo (`api` + `bi-studio` + `bi-dash` + `web` + PostgreSQL + Redis + Mailpit)**:
   ```bash
   docker compose up --build --wait
   ```
   - Portal blanco: `http://localhost:8080/` (`/register`, `/login`, `/verify`)
   - Estudio Gradio: `http://localhost:8080/bi/studio/` (autenticado vía Nginx `auth_request`)
   - Tablero Streamlit: `http://localhost:8080/bi/dash/` (autenticado vía Nginx `auth_request`)
   - Salud API: `http://localhost:8080/api/v1/health/live` y `/api/v1/health/ready`
3. **Despliegue producción (VM con Caddy HTTPS)**:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build --remove-orphans
   ```
   Cloud Build (`cloudbuild.yaml`) ejecuta `ruff`, `pytest --cov-fail-under=85` y construye las 4 imágenes (`api`, `web`, `bi-studio`, `bi-dash`).

## 2. Aprovisionamiento de un Nuevo Cliente en Un Comando (`scripts/new_tenant.py`)

Prepara un manifiesto YAML (`TenantManifest`), la carpeta de logos (`SVG`/`PNG` sin scripts ni rutas padre) y los archivos CSV/XLSX iniciales:

```bash
# Modo artefactos + subdominio Nginx + ingesta inicial:
python scripts/new_tenant.py --manifest ruta/comercializadora-xyz.yaml --output-dir tenants

# Modo PostgreSQL operativo (--use-db):
python scripts/new_tenant.py --manifest ruta/comercializadora-xyz.yaml \
  --admin-email admin@xyz.co --password "ClaveSegura2026!" --use-db
```

El comando valida el YAML contra Pydantic v2, aplica branding (`color_principal`, logo validado), genera `tenants/<slug>/nginx-subdomain.conf`, ingiere fuentes iniciales con perfilado/calidad y deja operativo el primer `DashboardSpec`.

## 3. Verificación, Pruebas y Carga

- **Unitarias y cobertura**: `python -m pytest tests/unit -v --cov=src/bi_empresarial --cov-fail-under=85`
- **Aislamiento RLS en PostgreSQL real**:
  ```bash
  docker compose -f docker-compose.test.yml up -d --wait
  TEST_DATABASE_URL=postgresql+psycopg://agrostats_test:agrostats_test_pw@localhost:5433/agrostats_test pytest tests/integration -v -m integration
  ```
- **Carga HTTP con Locust**:
  ```bash
  LOCUST_BEARER_TOKEN="<jwt>" locust -f locustfile.py --host http://localhost:8080
  ```

## 4. Respaldo y Recuperación

- Backup PostgreSQL:
  `docker compose exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > dagrobi-backup.sql`
- Ante rotación de llaves `BI_SECRETS_KEY`, re-cifrar registros de `bi.data_sources.encrypted_dsn` antes de retirar la clave previa.
