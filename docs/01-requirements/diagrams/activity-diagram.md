# Diagrama de Actividad — Flujos Críticos (Facturación Wompi y Pancha AI)
**Fase PDCO**: `PLAN` | **Skill Activa**: `01-requirements`

## 1. Flujo de Facturación Automática + Pago Wompi

```mermaid
flowchart TD
    A([Inicio: Cierre Servicio / Mantenimiento App]) --> B[Seleccionar Cliente, Unidad y Rubros]
    B --> C[Calcular Subtotales, Descuentos e Impuestos DIAN]
    C --> D[Generar Factura con Logo Oficial + QR y Link Wompi]
    D --> E{¿Enviar por Correo Corporativo?}
    E -->|Sí| F[Enviar vía EmailProviderPort]
    E -->|No| G[Descargar / Compartir PDF]
    F --> H[Cliente escanea QR o abre Link Wompi]
    G --> H
    H --> I{¿Pago Wompi Aprobado?}
    I -->|Sí| J[Registrar Recaudo + Asiento Contable PUC]
    I -->|No| K[Mantener Estado Pendiente / Recordatorio]
    J --> L([Fin: Factura Conciliada])
    K --> L
```

## 2. Flujo Human-in-the-Loop — Pancha AI Business (ISO/IEC 42001)

```mermaid
flowchart TD
    A([Usuario abre Avatar Video Pancha AI]) --> B[Envía consulta o instrucción]
    B --> C[BFF valida Rol/Equipo RBAC]
    C --> D[LLM DeepSeek/Qwen analiza intención]
    D --> E{¿Implica acción de escritura?}
    E -->|No · Solo lectura| F[Consultar fuentes autorizadas y responder]
    E -->|Sí · Escritura| G[Renderizar Tarjeta de Solicitud de Permiso]
    G --> H{¿Usuario aprueba acción?}
    H -->|Aprobar| I[Ejecutar Adapter Jira/Linear/CRM/Mail]
    H -->|Rechazar| J[Cancelar y registrar rechazo en auditoría]
    I --> K[Registrar Log ISO 42001 y confirmar en chat]
    F --> L([Fin])
    J --> L
    K --> L
```
