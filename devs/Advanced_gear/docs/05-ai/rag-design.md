# Diseño del Motor RAG Documental (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Tecnología Base** | PostgreSQL 16+ con extensión `pgvector` |
| **Proceso Fuente** | `P09_Gestion_Documental` (`QHSE-P-01` y Listado Maestro `QHSE-F-00`) |
| **Repositorio Binario** | SharePoint / OneDrive (vía Microsoft Graph API) |
| **Fecha** | 2026-12-24 |

---

## 1. Separación Estricta: Documentos vs. Datos Vivos
- **Documentos SGI y políticas (`QHSE-F-00`):** Recuperación semántica **RAG** en `pgvector` con citas obligatorias de código, versión y vigencia.
- **Datos operativos y transaccionales (`COM-F-02`, `OP-F-05/15/16`, `CP-F-08`, `ADM-F-21/22/30/32`, `QHSE-F-11`):** Consultados exclusivamente mediante **APIs de dominio** (nunca embeddings).
- **Indicadores (`P05` / `QHSE-F-71`):** Consultados a través del servicio analítico BI con las fórmulas validadas.

---

## 2. Pipeline de Ingesta Sincronizado con `P09` y `SP-03`

1. **Disparador de publicación (`P09`):** Solo al aprobarse una versión en `P09_Gestion_Documental` y actualizarse el listado maestro `QHSE-F-00`, el evento dispara la indexación.
2. **Exclusión automática de sensibles:** Todo documento clasificado `SENSIBLE` (salud ocupacional, biometría, nómina, expedientes médicos) o `OBSOLETO` queda **bloqueado para indexación RAG**.
3. **Extracción desde SharePoint/OneDrive:** El conector Microsoft Graph descarga el binario aprobado, extrae texto y metadatos (`doc_code`, `version`, `valid_until`, `classification`, `acl_roles`, `acl_areas`).
4. **Fragmentación y Embeddings:** Se divide en chunks semánticos y se almacena en `document_chunks` (`pgvector`).
5. **Pre-filtrado ACL obligatorio:** Antes del cálculo de similitud coseno, la consulta SQL filtra por `status = 'VIGENTE'`, `classification <= user_max_classification` y `acl_roles / acl_areas` del usuario autenticado.
6. **Retiro inmediato de obsoletos:** Cuando `P09` reemplaza una versión o vence una vigencia monitoreada por `SP-03`, los vectores anteriores se marcan inactivos/eliminados en el mismo flujo.
7. **Respuesta fundamentada:** Toda respuesta RAG cita obligatoriamente `[Código QHSE-F-00 | Versión | Vigencia]`.
