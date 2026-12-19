# POL-07 — Política de Uso de Inteligencia Artificial y Agentes Estandarizados

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `CI` (Científico de Datos Senior) y `DS` (Chief Data Steward)  
**Marco de referencia:** ISO/IEC 42001:2023 (Sistema de Gestión de IA)  

---

## 1. Propósito
Regular el uso de los agentes estandarizados Markdown de la carpeta `agents/` y de herramientas de IA generativa en las operaciones diarias de **DagroBI** y **StatsFirmCo**.

## 2. Reglas Obligatorias
- Todo empleado que use un agente de IA para tareas operativas **DEBE** partir de los agentes estandarizados ubicados en `agents/` para garantizar formato, calidad y cumplimiento de políticas.
- **NO DEBE** pegarse en modelos de IA públicos: contraseñas, API tokens, bases de datos completas con datos personales (PII), contratos firmados ni información confidencial protegida por NDA de clientes.
- **Verificación humana obligatoria (Human-in-the-Loop):** Todo código, cifra financiera, texto legal, diagnóstico BPMN o análisis estadístico generado con ayuda de IA **DEBE** ser revisado y validado por el responsable del rol antes de enviarse al cliente o subirse a producción.
- **NO DEBE** atribuirse a fuentes oficiales (DANE/SIPSA/IDEAM/DIAN) ninguna cifra producida por un LLM sin cruzarla contra la fuente real o una consulta verificada.
- Los agentes de `agents/` **DEBEN** versionarse en Git y revisarse cada 6 meses junto con los BPMN del rol correspondiente.
