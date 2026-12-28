# Arquitectura de Inteligencia Artificial (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a `P01` Chatbot Comercial, `P01B`, `P09` `QHSE-F-00` y canales del cliente) |
| **Fecha** | 2026-12-24 |
| **Principio Rector** | *La IA hereda estrictamente los permisos del usuario/canal, respeta `CP-PO-01` / Ley 1581 y nunca sustituye aprobaciones humanas de `SP-01`.* |

---

## 1. Dos Experiencias de IA Conectadas a los Procesos Refactorizados

| Dimensión | Chatbot Comercial Externo (`P01` — Fase 1) | Asistente Interno Autenticado (Fase 2 / Release 3) |
|---|---|---|
| **Audiencia** | Clientes, prospectos y visitantes externos | Colaboradores, coordinadores, QHSE y Gerencia |
| **Canales del Cliente** | Sitio Web, **WhatsApp Business Platform**, **Redes Sociales** | Portal Web Interno, **Microsoft Teams**, **Outlook** |
| **Procesos BPMN Conectados** | `P01_Gestion_Comercial` (respuesta automática + precalificación + `COM-F-02` + `CP-PO-01`) y `P08_PQR_Satisfaccion` (radicación/consulta PQR) | `P01`–`P10` (consultas vivas y borradores) + `P09` (RAG sobre `QHSE-F-00`) |
| **Conocimiento Permitido** | **Únicamente contenido público aprobado** (portafolio, FAQ, horarios) | Documentos vigentes de `QHSE-F-00` filtrados por ACL (`ADM-PO-03`) + APIs de negocio |
| **Seguridad y Controles** | Índice aislado; obliga consentimiento Ley 1581 / `CP-PO-01` antes de registrar lead; handoff a asesor comercial | Identidad OIDC + RBAC/ABAC; confirmación explícita en escrituras; **prohibido ejecutar aprobaciones de `SP-01`** |

---

## 2. Flujo de Orquestación de IA

```mermaid
flowchart LR
    C["Canales del Cliente\nWeb · WhatsApp · RRSS · Portal · Teams"] --> GW["AI Gateway\nAuth/Canal · Cuotas · Guardrails · Ley 1581"]
    GW --> ORCH["Orquestador IA\nClasificación de Intención y Contexto"]
    ORCH --> RAG["Motor RAG (pgvector)\nPre-filtro ACL + Vigentes QHSE-F-00"]
    ORCH --> TOOLS["Tools Backend Tipadas\nP01..P10 · Odoo · SharePoint (solo vía API)"]
    ORCH --> BPM["Motor BPMN\nInicia P01 / P06 / P08 o Handoff SP-02"]
    ORCH --> LLM["Proveedor LLM Desacoplado"]
    TOOLS --> AUD["Auditoría Inmutable (ToolInvocation)"]
```

---

## 3. Despliegue Progresivo por Etapas
1. **Etapa 1 (Sprint 4 — MVP / Sección 4.1):** Chatbot público en Web/WhatsApp integrado a `P01` (FAQ pública, captura de leads desde redes sociales en `COM-F-02`, validación `CP-PO-01` y handoff a asesor).
2. **Etapa 2 (Sprint 10):** Asistente interno RAG de solo lectura sobre documentos vigentes de `P09` (`QHSE-F-00` en SharePoint/OneDrive) con pre-filtro ACL y citas.
3. **Etapa 3 (Sprint 10):** Tools de consulta transaccional en vivo (órdenes `P02`, proveedores `P03B`, indicadores `P05`, hallazgos `P06`, PQR `P08`).
4. **Etapa 4 (Sprint 11):** Borradores asistidos con confirmación explícita (lead, tarjeta `QHSE-F-84`, requisición `CP-F-01`, solicitud documental) y conexión a Microsoft Teams.
5. **Etapa 5:** Optimización continua basada en métricas de groundedness, satisfacción y costo.
