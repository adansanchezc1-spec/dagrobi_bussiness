# Mapa de Entidades y Modelo Conceptual — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN` · **Skill Activa:** `01-requirements` |

> [!NOTE]
> Este documento presenta el modelo conceptual de entidades. Las claves foráneas, índices, tipos físicos y restricciones definitivas se consolidan en `docs/02-data-governance/data-dictionary.md` y en el diseño físico de Sprint 1.

---

## 1. Catálogo de Entidades por Dominio

| Dominio | Entidades Principales |
|---|---|
| **Identidad y Acceso** | `Usuario`, `Rol`, `Permiso`, `Area`, `Sesion` |
| **Comercial** | `Cliente`, `Contacto`, `Consentimiento`, `Lead`, `Oportunidad`, `Propuesta`, `Tiquete` |
| **Operaciones y Activos** | `OrdenServicio`, `Actividad`, `RecursoAsignado`, `EquipoActivo`, `MovimientoMaterial`, `Inspeccion`, `Mantenimiento` |
| **Compras y Proveedores** | `Proveedor`, `Requisicion`, `Cotizacion`, `OrdenCompra`, `Recepcion`, `EvaluacionProveedor` |
| **Talento Humano** | `Colaborador`, `Formacion`, `Competencia`, `DocumentoLaboral` |
| **QHSE / SGI** | `Riesgo`, `RequisitoLegal`, `Hallazgo`, `Incidente`, `Auditoria`, `AccionCorrectiva` |
| **Administrativo-Financiero** | `Gasto`, `CuentaPorPagar`, `Factura`, `CentroCosto` |
| **Gestión Documental** | `Documento`, `VersionDocumento`, `CategoriaDocumental`, `AprobacionDocumento`, `Vencimiento` |
| **Indicadores y BI** | `Indicador`, `Meta`, `Medicion`, `Resultado`, `Periodo` |
| **PQR y Satisfacción** | `PQR`, `RespuestaPQR`, `EncuestaSatisfaccion` |
| **Inteligencia Artificial** | `ConversacionIA`, `MensajeIA`, `SesionIA`, `ToolInvocation`, `FeedbackIA` |
| **Integración** | `SistemaExterno`, `Conector`, `Sincronizacion`, `EventoIntegracion`, `ErrorIntegracion` |
| **Automatización BPM** | `Proceso`, `InstanciaProceso`, `Tarea`, `Regla`, `Aprobacion`, `Notificacion` |

---

## 2. Diagrama Entidad-Relación (ER) Conceptual

```mermaid
erDiagram
    CLIENTE ||--o{ CONTACTO : "tiene"
    CLIENTE ||--o{ CONSENTIMIENTO : "otorga"
    CLIENTE ||--o{ LEAD : "origina"
    CLIENTE ||--o{ OPORTUNIDAD : "genera"
    CLIENTE ||--o{ ORDEN_SERVICIO : "contrata"
    CLIENTE ||--o{ PQR : "radica"

    LEAD ||--o| OPORTUNIDAD : "califica_a"
    OPORTUNIDAD ||--o{ PROPUESTA : "presenta"
    OPORTUNIDAD ||--o| ORDEN_SERVICIO : "convierte_en"

    ORDEN_SERVICIO ||--o{ ACTIVIDAD : "contiene"
    ORDEN_SERVICIO ||--o{ RECURSO_ASIGNADO : "requiere"
    ORDEN_SERVICIO ||--o{ MOVIMIENTO_MATERIAL : "registra"
    ORDEN_SERVICIO ||--o{ GASTO : "imputa"
    ORDEN_SERVICIO ||--o{ FACTURA : "origina"

    COLABORADOR ||--o{ RECURSO_ASIGNADO : "participa"
    COLABORADOR ||--o{ FORMACION : "realiza"
    COLABORADOR ||--o{ DOCUMENTO : "respalda"

    EQUIPO_ACTIVO ||--o{ RECURSO_ASIGNADO : "asigna"
    EQUIPO_ACTIVO ||--o{ MANTENIMIENTO : "recibe"

    PROVEEDOR ||--o{ COTIZACION : "presenta"
    PROVEEDOR ||--o{ ORDEN_COMPRAS : "recibe"
    PROVEEDOR ||--o{ EVALUACION_PROVEEDOR : "obtiene"
    PROVEEDOR ||--o{ DOCUMENTO : "entrega"

    REQUISICION ||--o{ COTIZACION : "solicita"
    REQUISICION ||--o| ORDEN_COMPRAS : "aprueba_en"
    ORDEN_COMPRAS ||--o{ RECEPCION : "verifica_en"

    HALLAZGO ||--o{ ACCION_CORRECTIVA : "genera"
    PQR ||--o{ HALLAZGO : "puede_derivar"

    INDICADOR ||--o{ MEDICION : "registra"
    INDICADOR ||--o{ META : "compara"

    DOCUMENTO ||--o{ VERSION_DOCUMENTO : "versiona"

    PROCESO ||--o{ INSTANCIA_PROCESO : "ejecuta"
    INSTANCIA_PROCESO ||--o{ TAREA : "contiene"
    INSTANCIA_PROCESO ||--o{ APROBACION : "registra"

    USUARIO ||--o{ CONVERSACION_IA : "inicia"
    CONVERSACION_IA ||--o{ MENSAJE_IA : "contiene"
    CONVERSACION_IA ||--o{ TOOL_INVOCATION : "audita"
```

---

## 3. Principios del Modelo de Datos

1. **Identificadores únicos y estables:** Todas las entidades usan `UUID` interno independiente del ID externo (`external_id`, `source_system`).
2. **Separación maestro vs. transaccional:** Catálogos y datos maestros (`Cliente`, `Proveedor`, `Colaborador`, `EquipoActivo`) se gobiernan aparte de eventos operativos (`OrdenServicio`, `Gasto`, `Medicion`).
3. **Relaciones explícitas e integridad referencial:** Sin referencias huérfanas; toda entidad crítica vincula su expediente documental y su `process_instance_id` cuando aplique.
4. **Catálogos y estados normalizados:** Estados controlados por máquinas de estado explícitas (patrón `State`).
5. **Auditoría y trazabilidad nativa:** Campos obligatorios `created_at`, `created_by`, `updated_at`, `updated_by`, `classification` y registro en log de auditoría para operaciones sensibles.
6. **Metadatos de sincronización:** `source_system`, `external_id`, `last_synced_at`, `sync_status`, `sync_hash`.
7. **Datos derivados reproducibles:** Los resultados de indicadores se calculan desde fuentes trazables, nunca sobrescribiendo datos crudos.
