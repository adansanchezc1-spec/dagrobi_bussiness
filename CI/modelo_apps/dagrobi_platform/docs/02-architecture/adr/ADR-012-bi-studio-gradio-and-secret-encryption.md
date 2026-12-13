# ADR-012: Estudio Gradio v1 (`bi-studio`) y Cifrado Simétrico de Credenciales (`cryptography`)

- **Fecha**: 2026-12-11
- **Estado**: Aceptado
- **Fase PDCO**: `PLAN → DEVELOPMENT`
- **Estándares**: SWEBOK, OWASP Cryptographic Storage, Reglas DagroBI (4, 8, 11)

---

## 1. Contexto

La Fase 2 requiere:
1. Almacenar de forma segura credenciales de bases de datos de solo lectura aportadas por clientes.
2. Exponer el servicio **Estudio Gradio v1 (`bi-studio`)** detrás de Nginx para crear/versionar la ficha `ClientSpec`, subir archivos o configurar fuentes, revisar/confirmar el mapeo y consultar el reporte de calidad.

## 2. Decisión

1. **Incorporar `cryptography>=43,<45` y `python-multipart>=0.0.12,<1` en el extra `bi-core` de `pyproject.toml`**:
   - `cryptography` provee `Fernet` (AES-128-CBC + HMAC-SHA256 con rotación vía `MultiFernet`) sin implementar primitivas criptográficas propias.
   - `python-multipart` habilita recepción `multipart/form-data` en `/api/v1/bi/sources/upload` (con respaldo `application/json` base64 acotado para clientes finos y pruebas sin dependencia multipart).
   - La llave se inyecta por variable de entorno `BI_SECRETS_KEY` (o KMS/Secret Manager en producción). En ausencia de configuración en producción, el adaptador falla de forma explícita (*fail-closed*).

2. **Servicio delgado `src/bi_studio/` detrás de Nginx (`ADR-009`)**:
   - `bi-studio` no importa SQLAlchemy, no conoce `DATABASE_URL` ni `JWT_SECRET_KEY`.
   - Toda acción (onboarding guiado/chat, carga de archivos, confirmación de mapeo y consulta de calidad) pasa por `BiStudioApiClient` (`httpx`) hacia `/api/v1/bi/*` reenviando la cookie `dagrobi_bi` (o cabecera de sesión en pruebas).
   - Se separa el controlador puro `StudioController` de la construcción de bloques Gradio (`build_studio_blocks`), permitiendo pruebas unitarias y de integración completas sin acoplar la lógica al ciclo de vida del servidor Gradio.
   - Se integra como contenedor independiente en `docker-compose.yml` (`bi-studio`) y `infra/docker/nginx.conf` bajo `location /bi/studio/` protegido por `auth_request /api/v1/bi/session/introspect` con soporte WebSocket y CSP dedicada.

## 3. Consecuencias

- **Positivas**: Aislamiento estricto de credenciales y base de datos respecto al frontend Gradio; testabilidad total del controlador; cumplimiento de las Reglas 4 y 8.
- **Negativas / Trade-offs**: Requiere configurar `BI_SECRETS_KEY` en `.env` o Secret Manager cuando se habiliten conectores a bases de datos externas.
