# Matriz de Autoridad de Datos (Data Ownership) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Principio Rector** | *Una entidad, una única fuente oficial (System of Record). Centralizar no es copiar indiscriminadamente.* |

---

## 1. Matriz de Autoridad de Fuentes

| Tipo de Información | Fuente Oficial Propuesta (System of Record) | Rol de la Plataforma Central | Regla de Conflicto | Validación Pendiente |
|---|---|---|---|---|
| **Contactos y CRM** | Por validar: Odoo o Plataforma Central | Consulta, índice canónico e integración | Fuente designada prevalece | `P-01` |
| **Ventas y Alquileres** | Odoo (sujeto a validación) | Consulta, seguimiento comercial e integración | Odoo es maestro | `P-01` |
| **Inventarios y Traslados** | Odoo (sujeto a validación) | Registro de movimientos operativos y conciliación | Odoo es maestro de saldos | `P-01` |
| **Mantenimiento de Activos** | Odoo o Plataforma Central (según alcance) | Fuente definida por decisión en Sprint 0 | Por definir en Sprint 0 | `P-01` |
| **Contabilidad, Pagos y Facturación** | Odoo (libro oficial) | Digitalización de soportes, aprobaciones y consulta | Odoo es libro oficial; sin doble escritura contable | `P-01` |
| **Colaboradores (RRHH)** | Buk (sujeto a validación) | Datos mínimos autorizados, formación y vencimientos | Buk es maestro de ficha laboral | `P-02` |
| **Archivos Corporativos** | SharePoint / OneDrive (candidato) | Metadatos, relaciones, versiones, permisos y RAG | Repositorio guarda binario; Plataforma gobierna metadatos | `P-03`, `P-11` |
| **Procesos Automatizados (BPMN)** | **Plataforma Central** | Fuente oficial de instancias, tareas y aprobaciones | Plataforma es autoridad única | `P-08` |
| **Indicadores Corporativos (BI)** | **Plataforma Central** | Fuente de consolidación, cálculo y tendencias | Plataforma es autoridad única | `P-14` |
| **Conversaciones y Auditoría IA** | **Plataforma Central** | Fuente oficial de auditoría conversacional y feedback | Plataforma es autoridad única | `P-04` |

> [!WARNING]
> **Prohibición de doble escritura sin control:** No se permitirá que dos sistemas modifiquen libremente el mismo atributo de una entidad sin una regla explícita de precedencia o resolución humana. Se evita la regla genérica *"último gana"* de forma indiscriminada.

---

## 2. Roles de Gobierno de Datos

| Rol | Responsabilidad |
|---|---|
| **Data Owner** | Líder de área que aprueba definiciones, uso, acceso y nivel de calidad de su dominio. |
| **Data Steward** | Mantiene catálogos, reglas de validación, calidad diaria y conciliación de duplicados. |
| **Data Custodian (TI)** | Administra PostgreSQL, cifrado, respaldos, alta disponibilidad y operación técnica. |
| **Integration Owner** | Responsable técnico y funcional de cada conector (Odoo, M365, Buk, WhatsApp). |
| **Privacy / Security Owner** | Valida clasificación (`ADM-PO-03`), finalidad, consentimiento (Ley 1581) y retención. |

---

## 3. Ciclo de Vida y Retención
Para cada categoría de datos se documentará en Sprint 0 (`P-11`):
- Finalidad y base jurídica de tratamiento.
- Plazo de conservación activa y archivo histórico.
- Reglas de bloqueo, anonimización o eliminación segura.
- Procedimiento para atender derechos de titulares (consulta, rectificación, supresión y revocación de consentimiento).
