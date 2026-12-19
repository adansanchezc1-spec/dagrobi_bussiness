# POL-06 — Política de Segregación de Funciones (SoD), Conflictos de Interés y Conducta

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `DIR` (Dirección General) y `HR-FIN`  
**Referencia:** `Base/human_resources/01-organizational-chart-and-governance.md`  

---

## 1. Segregación de Funciones Obligatoria (SoD)
Para prevenir errores materiales, fraudes o conflictos de interés entre **DagroBI** y **StatsFirmCo**:
- **NO DEBE** la misma persona aprobar un gasto/proveedor y además ejecutar el pago sin segunda verificación de `DIR` (salvo cuando el fundador opere temporalmente en etapa temprana, caso en el cual toda transacción queda en `audit_log`).
- **NO DEBE** quien desarrolla un cambio crítico aprobar su propia auditoría de seguridad en clientes corporativos (`Plan Corporativo`).
- **NO DEBE** el rol `AUDITOR` tener permisos de escritura en contabilidad ni en producción.
- El rol `FACTURADOR` puede emitir facturas y registrar recaudos, pero **NO DEBE** anular facturas ni modificar asientos manuales (competencia exclusiva de `CONTADOR` y `ADMIN`).

## 2. Conflictos de Interés y Confidencialidad
- Todo colaborador **DEBE** declarar por escrito cualquier vínculo comercial, familiar o de consultoría paralela con clientes, competidores o proveedores de DagroBI o StatsFirmCo.
- **NO DEBE** reutilizarse código propietario, datos confidenciales ni modelos entrenados con datos privados de un cliente en proyectos de otro cliente sin autorización escrita.

## 3. Código de Conducta
- Comunicación profesional, basada en hechos y respetuosa en todos los canales (GitHub, Jira, correo, WhatsApp Business y reuniones con clientes).
- Cero tolerancia al acoso, discriminación, falsificación de métricas o incumplimiento deliberado de acuerdos de confidencialidad (NDA).
