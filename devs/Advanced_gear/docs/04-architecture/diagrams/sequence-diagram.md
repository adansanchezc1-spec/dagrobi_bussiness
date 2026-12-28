# Diagramas de Secuencia UML (v2.0 — Procesos Refactorizados) — Advanced Gear

**Fase PDCO:** `PLAN → DEVELOPMENT` · **Skill Activa:** `02-architecture`

---

## 1. Flujo Integrado `P01` ↔ `P02` ↔ `P07` (Lead RRSS / Chatbot → Operación → Facturación Odoo)

```mermaid
sequenceDiagram
    actor Cliente as Pool Cliente (Web / WhatsApp / RRSS)
    participant Bot as Chatbot IA / P01
    participant DB as PostgreSQL + Outbox (SP-04)
    participant BPM as Motor BPMN
    participant P02 as Operaciones (P02)
    participant Odoo as Odoo (Activos / Inv / Factura)
    participant P07 as Finanzas (P07)

    Cliente->>Bot: Consulta o lead desde RRSS / Web / WhatsApp
    Bot->>DB: Validar consentimiento Ley 1581 / CP-PO-01 y registrar COM-F-02
    Bot-->>Cliente: Respuesta automática FAQ / precalificación
    Bot->>BPM: Asignar asesor (P01) → Propuesta (SP-01 si supera umbral)
    Cliente->>BPM: Acepta propuesta y envía orden/contrato
    BPM->>P02: callActivity Activar Gestión Operativa (P02)
    P02->>Odoo: Validar activos + registrar OP-F-16 (salida) y OP-F-15 (entrada) vía SP-04
    P02->>BPM: Enviar OP-F-05 + COM-F-01 firmado (cierre P02)
    Note over BPM: P01 captura evento intermediateCatchEvent (Cierre P02)
    BPM->>P07: Solicitar facturación (ADM-F-32)
    P07->>Odoo: Emitir factura en Odoo vía SP-04 (idempotente)
    BPM-->>Cliente: Enviar factura y encuesta COM-F-07/08 (P08)
```

---

## 2. Flujo `P03B` + `SP-03` + `SP-02` + `SP-05` (Auditoría Documental y Reporte de Incumplimientos)

```mermaid
sequenceDiagram
    participant Timer as Timer Periódico / P03
    participant P03B as Auditoría Proveedores (P03B)
    participant SP03 as SP-03 Validación Documental
    participant SP02 as SP-02 Notificaciones (Outlook/WA)
    actor Prov as Pool Proveedor
    participant SP05 as SP-05 Escalamiento SLA
    participant QHSE as Compras / QHSE

    Timer->>P03B: Disparar auditoría CP-F-03/07/08
    P03B->>SP03: Auditar vigencias y checklist documental
    alt Documentos faltantes o vencidos
        SP03->>SP02: Solicitar soportes al proveedor
        SP02-->>Prov: Correo / WhatsApp con enlace seguro
        alt Proveedor responde a tiempo
            Prov->>P03B: Carga documentos (intermediateCatchEvent)
            P03B->>QHSE: Revisar conformidad CP-F-08
        else SLA vencido sin respuesta
            P03B->>P03B: Generar Reporte Automático de Incumplimientos
            P03B->>SP05: Bloquear proveedor y escalar a Compras/QHSE
            SP05->>SP02: Notificar incumplimiento y solicitar plan de acción
        end
    end
```

---

## 3. Flujo `P01B` (Campañas y Envíos Masivos con Filtro Ley 1581 / `CP-PO-01`)

```mermaid
sequenceDiagram
    actor Mkt as Comercial / Marketing
    participant P01B as Motor P01B
    participant DB as PostgreSQL (COM-F-02)
    participant SP04 as SP-04 Outbox / RabbitMQ
    participant Canal as Outlook (Graph) / WhatsApp API
    actor Dest as Pool Contactos

    Mkt->>P01B: Crear campaña y segmentar audiencia
    P01B->>DB: Consultar contactos COM-F-02
    P01B->>P01B: Filtrar autorización vigente Ley 1581 / CP-PO-01
    P01B->>DB: Registrar bitácora de consentimiento y excluidos
    P01B->>SP04: Encolar envío masivo con idempotencyKey
    SP04->>Canal: Despachar por Correo y/o WhatsApp
    Canal-->>Dest: Entrega de campaña + enlace opt-out
    Dest-->>Canal: Solicitud de baja (opt-out)
    Canal->>P01B: Webhook opt-out → actualizar COM-F-02 inmediatamente
```
