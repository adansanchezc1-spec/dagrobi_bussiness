# Catálogo de Datos Maestros y Calidad de Datos — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Marco de Referencia** | DAMA-DMBOK · PDCO: `PLAN` |

---

## 1. Estrategia de Consolidación en 5 Pasos

> [!IMPORTANT]
> La centralización de datos se gestiona como un proyecto transversal con entregables propios. **No se debe migrar todo de una vez.**

1. **Inventario de fuentes:** Identificar tablas, archivos Excel/Word, módulos Odoo/Buk/M365, formatos, APIs, responsables y duplicidades reales.
2. **Modelo de datos maestro:** Definir entidades canónicas (`Cliente`, `Proveedor`, `Colaborador`, `OrdenServicio`, `Documento`, `EquipoActivo`, catálogos).
3. **Integración y normalización:** Mapear campos, limpiar datos, homologar identificaciones (NIT/cédula), resolver duplicados y fijar reglas de sincronización.
4. **Consolidación controlada:** Migrar únicamente los datos aprobados mediante staging + reporte de errores + firma de Data Owner.
5. **Gobierno continuo:** Medir calidad periódicamente, detectar inconsistencias, gestionar cambios y auditar sincronizaciones.

---

## 2. Catálogo Inicial de Dominios de Datos Maestros

| Dominio | Data Owner Sugerido | Fuente Candidata | Datos Críticos | Clasificación |
|---|---|---|---|---|
| **Clientes y Contactos** | Dirección Comercial | Odoo (por validar) | NIT/ID, razón social, contactos, consentimiento | Uso Interno / Confidencial |
| **Oportunidades y Ventas** | Dirección Comercial | Odoo (por validar) | Etapa, valor estimado, propuesta, responsable | Confidencial |
| **Proveedores y Contratistas** | Compras | Odoo o Plataforma Central | NIT, razón social, criticidad, documentos, evaluación | Uso Interno / Confidencial |
| **Colaboradores** | Talento Humano | Buk (sujeto a validación) | Identificación, cargo, estado, competencias | Confidencial / Sensible |
| **Activos e Inventario** | Operaciones y Activos | Odoo (sujeto a validación) | Código, serial, ubicación, estado, calibración | Uso Interno |
| **Servicios y Órdenes** | Operaciones | Plataforma Central / Odoo | Alcance, cliente, asignación, ejecución, cierre | Confidencial |
| **Documentos SGI** | QHSE / Propietario | SharePoint / OneDrive (metadatos en Plataforma) | Código, versión, aprobación, vigencia, ACL | Según `ADM-PO-03` |
| **Finanzas y Facturación** | Finanzas | Odoo (libro oficial) | Gastos, CxP, facturas, centros de costo, soportes | Confidencial |
| **Indicadores Corporativos** | Dueño Proceso / QHSE | Plataforma Central | Fórmula, meta, periodo, resultado, evidencia | Uso Interno / Confidencial |
| **Conversaciones y Auditoría IA** | TI / Seguridad | Plataforma Central | Sesiones, mensajes, citas, tool calls, feedback | Uso Interno / Confidencial |

---

## 3. Dimensiones y Reglas de Calidad de Datos

| Dimensión | Definición | Reglas Iniciales de Control |
|---|---|---|
| **Completitud** | Presencia de todos los atributos obligatorios | Campos requeridos por etapa; bloqueo de transición BPM si faltan datos clave |
| **Unicidad** | Ausencia de duplicados no intencionales | Normalización de NIT/identificación y razón social antes de crear Cliente/Proveedor |
| **Validez** | Conformidad con formatos y catálogos | Regex para correos/teléfonos, catálogos cerrados de estados, monedas y centros de costo |
| **Consistencia** | Coherencia entre sistemas sincronizados | Reconciliación periódica (conteos y hashes) entre PostgreSQL y Odoo/Buk |
| **Exactitud** | Correspondencia con la realidad del negocio | Validación humana en conciliación de duplicados y cierres operativos |
| **Oportunidad (Actualidad)** | Datos disponibles dentro del tiempo esperado | Alertas si un conector supera su ventana de sincronización o backlog |
| **Trazabilidad** | Linaje completo del dato | `source_system`, `external_id`, `created_by`, `updated_at` y log de auditoría |

---

## 4. Indicadores de Gobierno de Datos
- Porcentaje de entidades críticas con `Data Owner` y `Data Steward` asignados.
- Índice de calidad por dominio (completitud y validez).
- Tasa de registros duplicados detectados vs. conciliados.
- Tasa de éxito de sincronizaciones por conector y latencia promedio.
- Número de documentos sin clasificación o vencidos sin revisión.
- Incidentes de acceso excepcional o anomalías de permisos.
