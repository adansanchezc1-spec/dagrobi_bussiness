# ADR-009: Gateway de Autenticación para bi-studio (Gradio) y bi-dash (Streamlit)

- **Fecha**: 2026-12-11
- **Estado**: Aceptado
- **Fase PDCO**: `PLAN → DEVELOPMENT`
- **Estándares**: SWEBOK, OWASP ASVS (Session Management), Zero Trust Internal Services

---

## 1. Contexto

Los nuevos servicios `bi-studio` (Gradio) y `bi-dash` (Streamlit) sirven aplicaciones SSR/SPA con canales WebSocket y SSE persistentes desde el navegador. Sin embargo:

1. El portal actual (`app/landing`, `app/dash`) almacena el JWT en `sessionStorage` y lo envía por cabecera `Authorization: Bearer`. Las navegaciones de página completa y los *handshakes* WebSocket del navegador no adjuntan cabeceras `Authorization` personalizadas.
2. El requerimiento arquitectónico exige que ni Gradio ni Streamlit accedan directamente a PostgreSQL ni posean el secreto `JWT_SECRET_KEY`; ambos deben validar la sesión contra la API FastAPI existente y consumir sus endpoints.

## 2. Decisión

Adoptar un **Gateway de Sesión BI con Cookie Opaca + `auth_request` en Nginx**:

1. **Intercambio Bearer → Cookie BI (`POST /api/v1/bi/session`)**:
   - El frontend autenticado solicita una sesión BI enviando su JWT `Bearer` vigente.
   - La API emite un token aleatorio opaco (32 bytes URL-safe), almacena el hash SHA-256 en Redis (`dagrobi:v3:bi_sess:<sha256>`) con la identidad del `Principal` (`tenant_id`, `user_id`, `email`, `roles`, `is_platform_admin`) y TTL deslizante de 15 minutos (`BI_SESSION_TTL_SECONDS`).
   - Devuelve cookie `dagrobi_bi` con atributos `HttpOnly`, `SameSite=Strict`, `Path=/bi` y `Secure` en entornos HTTPS.

2. **Introspección (`GET /api/v1/bi/session/introspect`)**:
   - Nginx protege `/bi/studio/` y `/bi/dash/` mediante `auth_request` apuntando a `/api/v1/bi/session/introspect`.
   - Antes de reenviar al upstream de Gradio o Streamlit, Nginx limpia las cabeceras `X-BI-*` entrantes del cliente e inyecta las verificadas (`X-BI-Tenant`, `X-BI-User`, `X-BI-Email`, `X-BI-Roles`).
   - Cada conexión WebSocket pasa por el mismo `auth_request` en su *handshake* HTTP inicial.

3. **Revocación explícita (`DELETE /api/v1/bi/session`)**:
   - Al cerrar sesión, la API elimina el registro en Redis y expira la cookie, resolviendo la falta de revocación del JWT stateless para el módulo BI.

4. **Servicios BI como clientes finos de la API**:
   - `bi-studio` y `bi-dash` corren en red interna sin puertos públicos y reenvían la cookie `dagrobi_bi` (o un token de servicio con ámbito explícito en llamadas server-to-server) hacia `/api/v1/bi/*`.

## 3. Consecuencias

- **Positivas**: Cero exposición de `JWT_SECRET_KEY` o credenciales PostgreSQL en Gradio/Streamlit; protección contra CSRF (`SameSite=Strict` + XSRF nativo); revocación inmediata de sesión; sin tokens sensibles en URLs o logs de acceso.
- **Negativas / Trade-offs**: En despliegues Cloud Run, los servicios `dagrobi-bi-studio` y `dagrobi-bi-dash` requerirán *session affinity* para Streamlit/Gradio y conectividad privada o invocación autenticada desde el Nginx web.
