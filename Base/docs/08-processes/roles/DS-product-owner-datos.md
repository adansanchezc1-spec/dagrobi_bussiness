# Ficha BPMN del Rol `DS` — Product Owner de Datos / Chief Data Steward

**Unidades:** `[DAGROBI]` y `[STATSFIRMCO]` (Servicio `S4` Curaduría DAMA + Gobierno de Datos)  
**Procesos:** `P-MIS-02` (S4), `P-APO-04` (Ley 1581), Gobierno de Calidad (`POL-05`)  
**Políticas clave:** `POL-02`, `POL-05`, `POL-07` · **Agente asociado:** `agents/04-DS-product-owner-datos.md`

## Flujo Operativo BPMN del Rol `DS`

```mermaid
flowchart TD
    START(("Inicio: Nuevo Dataset / Servicio S4 / Solicitud ARCO")) --> S1["Auditar fuentes oficiales (SIPSA, EVA, ICA, IDEAM o ERP cliente)"]
    S1 --> S2["Evaluar completitud, nulos, duplicados, linaje y PII (DAMA-BOK)"]
    S2 --> G1{"¿Contiene datos personales (PII) o baja calidad?"}
    G1 -->|"Contiene PII"| S3["Aplicar anonimización / reglas Ley 1581 (POL-02)"]
    G1 -->|"Baja calidad"| S4["Definir reglas de curaduría e imputación documentada con DO/CI"]
    G1 -->|"Aprobado"| S5["Certificar dataset en Capa Gold (ISO 25012 — Cero datos ficticios)"]
    S3 & S4 --> S5
    S5 --> S6["Publicar diccionario de datos y cerrar ticket Jira CRM-XX"]
    S6 --> END(("Fin: Datos Certificados"))
```

## Reglas Obligatorias del Rol
- **NO DEBE** autorizar la publicación de datasets con cifras inventadas o sin linaje de fuente.
- **DEBE** garantizar cumplimiento de la Ley 1581 de 2012 en cualquier flujo que toque datos personales.
