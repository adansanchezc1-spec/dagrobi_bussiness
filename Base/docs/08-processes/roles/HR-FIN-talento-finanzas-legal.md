# Ficha BPMN del Rol `HR-FIN` — Coordinador de Talento Humano, Finanzas y Legal

**Unidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Procesos:** `P-MIS-04` (Facturación/Cobro), `P-APO-01` (Talento), `P-APO-02` (Gastos), `P-APO-04` (Ley 1581), `P-EST-02` (Legal)  
**Políticas clave:** `POL-01`, `POL-02`, `POL-04`, `POL-06` · **Agente asociado:** `agents/08-HR-FIN-talento-finanzas-legal.md`

## Flujo Operativo BPMN del Rol `HR-FIN`

```mermaid
flowchart TD
    START(("Inicio: Evento Financiero, Laboral o Legal")) --> G0{"¿Tipo de evento?"}
    G0 -->|"Facturación / Cobro"| F1["Validar cliente (NIT DIAN Mód-11) -> Emitir FE-XXXX ([DAGROBI] / [STATSFIRMCO])"]
    F1 --> F2["Enviar PDF desde @dagrobi.com -> Registrar Recaudo en Suite Contable"]
    G0 -->|"Gasto / Compra"| E1["Verificar aprobación DIR si >$1M -> Registrar Egreso EG-XXXX (<5 días)"]
    G0 -->|"Legal / Talento"| L1["Archivar PDF firmado en Drive Legal Privado -> Actualizar 10-legal/INDEX.md"]
    F2 & E1 --> C1["Verificar Partida Doble + Estados Financieros + Backup .sqlite semanal"]
    C1 & L1 --> END(("Fin: Registro Contable y Legal al Día"))
```

## Reglas Obligatorias del Rol
- **DEBE** verificar `NIT 1019606600-1` y el prefijo `[DAGROBI]` / `[STATSFIRMCO]` en toda factura emitida.
- **NO DEBE** borrar facturas ni asientos; toda corrección se realiza por contra-asiento inverso (`POL-04`).
- **NO DEBE** subir PDFs con cédulas, RUT o contratos firmados a Git (`POL-02`).
- **DEBE** descargar respaldo `.sqlite` semanalmente a Drive privado (`POL-01`).
