# Plan Maestro — Portal Interno, Procesos BPMN, Políticas, Agentes y Servicio S6

**Empresa:** DagroBI · StatsFirm Colombia  
**Fecha:** 2026-12-19  
**Fase PDCO:** `PLAN` (Skill 01 + Skill 02)  
**Estado:** Borrador para aprobación. No se ha implementado nada de esto todavía.

---

## 1. Qué se pidió y cómo se organiza

| # | Pedido | Entregable | Ubicación propuesta |
| :-- | :--- | :--- | :--- |
| 1 | Añadir un enlace al README | Fila nueva en `README.md` | `README.md` (raíz) |
| 2 | NIT `1019606600-1` | Actualizar NIT en facturación, docs y portal | Varios (ver §5) |
| 3 | BPMN por rol, por proceso y por tipo de proceso | Diagramas `.bpmn` + vista Mermaid | `Base/docs/08-processes/` |
| 4 | Reglas y políticas claras | Manual de políticas por tema | `Base/docs/09-policies/` |
| 5 | Agentes estandarizados en Markdown | Un agente por rol + plantilla | `agents/` |
| 6 | HTML base como página interna de trabajo | Portal interno con enlaces, procesos, políticas, agentes | `portal/` |
| 7 | Servicio S6 Ingeniería de Software | Nuevo SKU en el facturador | `serviceCatalog.js` |
| 8 | Lugar para documentación legal | Carpeta y índice legal | `Base/docs/10-legal/` |
| 9 | Plan y mejoras | Este documento | `Base/docs/08-internal-portal/` |

---

## 2. Hallazgos que cambian el diseño

1. **El HTML actual es un visor de 58 diagramas Mermaid** (`Base/visor-diagramas-mermaid.html`, 352 KB). No es una página de enlaces. Se propone reutilizar su estilo y su barra lateral, y convertirlo en el portal.
2. **El repo `dagrobi_bussiness` es privado y GitHub Pages no funciona en repos privados** con tu plan actual. Esto ya nos pasó con la contabilidad.
3. **Documentación legal, políticas internas y datos de empleados no deben ir a un sitio público.** Publicar el portal en GitHub Pages público los expondría. Esta es la decisión más importante del plan.
4. **Dos NIT en conflicto.** El repo usa `901.452.880-1` (persona jurídica). El nuevo es `1019606600-1`. Verifiqué el dígito de verificación con el algoritmo DIAN: para `1019606600` el DV es `1`, así que el número es válido. Un NIT de 10 dígitos suele corresponder a una persona natural, no a una S.A.S. Hay que confirmar cuál es el NIT oficial antes de facturar.
5. **Ya existen 8 cargos documentados** en `Base/human_resources/02-job-manuals-and-role-profiles.md` y reglas de segregación de funciones (SoD) en el organigrama. Los BPMN, políticas y agentes deben salir de ahí para no inventar roles.

### Roles existentes (base para BPMN y agentes)
`DIR` Director General · `DA` Director Comercial · `PF` Consultor de Procesos y FinOps · `DS` Product Owner de Datos · `DO` Ingeniero DataOps · `CI` Científico de Datos · `BI` Analista BI/UX · `HR-FIN` Talento Humano, Finanzas y Legal.

---

## 3. Arquitectura propuesta del portal interno

```mermaid
flowchart LR
    U["Empleado autenticado"] --> A["Control de acceso (SSO o contraseña)"]
    A --> P["Portal interno (HTML estático)"]
    P --> E["Enlaces: CRM, Jira, Contabilidad, Web, AgroStats"]
    P --> B["Procesos BPMN por rol"]
    P --> L["Políticas y reglas"]
    P --> G["Agentes Markdown por rol"]
    P --> J["Documentación legal (acceso restringido)"]
    R[("Repo privado dagrobi_bussiness")] -->|"CI/CD"| P
```

### Opciones de publicación (decidir una)

| Opción | Costo | Privacidad | Esfuerzo | Recomendación |
| :--- | :--- | :--- | :--- | :--- |
| **A. Cloudflare Pages + Cloudflare Access** | \$0 (hasta 50 usuarios) | Login por correo corporativo, repo sigue privado | Bajo | **Recomendada** |
| **B. Google Cloud Run + Identity-Aware Proxy** | ~\$0–5/mes | Login con cuenta Google, ya usas Cloud Run | Medio | Buena si ya usan Google Workspace |
| **C. Solo local / en el repo** | \$0 | Máxima, sin URL pública | Mínimo | Para empezar, sin acceso remoto |
| **D. GitHub Pages público** | \$0 | **Expone todo** | Bajo | **No recomendada** para contenido interno |

Los documentos legales **nunca** deben ir al repo público `dagrobi-accounting`.

---

## 4. Diseño de cada entregable

### 4.1 BPMN por rol, proceso y tipo de proceso
- **Tipos de proceso (3):** Estratégicos (dirección, planeación), Misionales (venta y entrega de servicios S1–S6), de Apoyo (finanzas, RRHH, legal, TI).
- **Un archivo por proceso**, con carriles (`swimlanes`) por rol, en BPMN 2.0 XML. Los `.bpmn` abren en Camunda Modeler o bpmn.io. Ya hay ejemplos en `Base/human_resources/`.
- **Cada rol tendrá una ficha** que lista los procesos donde participa y lo que le toca hacer en cada paso.
- **Procesos iniciales propuestos (12):**

| Tipo | Proceso | Roles involucrados |
| :--- | :--- | :--- |
| Estratégico | Planeación anual y presupuesto | DIR, HR-FIN, DA |
| Estratégico | Gestión de riesgos y cumplimiento | DIR, HR-FIN |
| Misional | Captación y calificación de leads (CRM) | DA, PF |
| Misional | Propuesta, negociación y cierre | DA, DIR |
| Misional | Entrega de servicio S1–S5 | PF, DS, DO, CI, BI |
| Misional | Entrega de servicio S6 Ingeniería de Software | DO, CI, PF |
| Misional | Facturación y cobro | HR-FIN, DA |
| Apoyo | Contratación y onboarding | HR-FIN, DIR |
| Apoyo | Gestión de gastos y compras | HR-FIN, DIR |
| Apoyo | Soporte postventa y tickets (Jira) | DO, DA |
| Apoyo | Gestión de cambios y despliegues | DO, DS |
| Apoyo | Tratamiento de datos personales (Ley 1581) | DS, HR-FIN |

### 4.2 Políticas y reglas
Un documento por tema, todos con la misma estructura: **Propósito, Alcance, Reglas (verbos de obligación: debe / no debe), Responsable, Excepciones, Sanción, Revisión**.

Políticas propuestas: seguridad de la información, protección de datos personales (Ley 1581 de 2012), uso de herramientas y cuentas, gestión de accesos, facturación y cobro, gastos y compras, calidad de datos, trabajo remoto, conflictos de interés (SoD), uso de IA y agentes, código de conducta.

### 4.3 Agentes estandarizados (carpeta `agents/`)
- Una **plantilla única** con secciones fijas: Rol, Objetivo, Entradas, Proceso paso a paso, Salidas, Reglas y límites, Herramientas permitidas, Criterios de calidad, Cuándo escalar.
- **Un agente por cada rol** (8) más 2 transversales: *Facturador* y *Gestor del CRM*.
- Cada agente enlaza al BPMN y a las políticas de su rol.
- **Regla de seguridad:** los agentes no contienen credenciales ni datos de clientes.

### 4.4 Portal interno (`portal/`)
Secciones: Inicio con búsqueda, Enlaces (CRM, Jira, Contabilidad, dagrobi.com, AgroStats), Mi rol, Procesos (BPMN), Políticas, Agentes, Legal, Visor de los 58 diagramas existentes, Tablero técnico (estado de repos, CI y despliegues).

### 4.5 Documentación legal (`Base/docs/10-legal/`)
Carpetas: `constitucion/`, `tributario/`, `contratos-clientes/`, `contratos-laborales/`, `propiedad-intelectual/`, `proteccion-datos/`, `licencias/`, `plantillas/`. Más un `INDEX.md` con tabla: documento, responsable, fecha de vigencia, fecha de renovación, ubicación.  
**Nota:** los PDF reales con datos personales deben guardarse en almacenamiento privado (Drive corporativo) y el repo solo debe tener el índice y los enlaces.

### 4.6 Servicio S6 en el facturador

| Plan | Precio (COP) |
| :--- | ---: |
| S6-EXP Express | \$2.000.000 |
| S6-STD Estándar | \$4.000.000 |
| S6-CRP Corporativo | \$10.000.000 |

Cambios técnicos: nuevas filas en `serviceCatalog.js`, ajuste del motor de rebajas (hoy solo cuenta las familias `S1–S5`), pruebas unitarias nuevas y changelog.

---

## 5. Mejoras propuestas al sistema

| # | Mejora | Beneficio | Prioridad |
| :-- | :--- | :--- | :--- |
| 1 | **Verificar y unificar el NIT** en `metadata.json`, facturas, README y portal | Evita facturas con NIT incorrecto | Alta |
| 2 | **Publicar el portal con login** (Opción A o B) | Protege políticas y legal | Alta |
| 3 | **Base de datos compartida (Supabase)** para contabilidad | Hoy los datos viven en un solo navegador; si se borra el caché se pierden | Alta |
| 4 | **Respaldos automáticos** de la base contable | Evita pérdida de datos | Alta |
| 5 | **Rotar el token de Jira** que se compartió en el chat | El token quedó expuesto en la conversación | Alta |
| 6 | **Crear el tablero Kanban** del CRM (falta el permiso `project`) | CRM visual | Media |
| 7 | **Factura electrónica DIAN** con un proveedor tecnológico habilitado | Hoy las facturas son comerciales, no válidas ante la DIAN | Media |
| 8 | **Actualizar acciones de GitHub** (aviso de Node 20 obsoleto) | Evita fallos futuros de CI | Baja |
| 9 | **Validar enlaces automáticamente** (CI que revisa que no haya enlaces rotos) | Resuelve que "los enlaces siempre se pierden" | Media |
| 10 | **Un solo documento de verdad para precios** (`prices/` y `serviceCatalog.js` hoy están desalineados tras el -50%) | Evita cobrar un precio distinto al publicado | Alta |

> **Alerta sobre el punto 10:** los documentos de `Base/prices/` siguen con los precios originales, mientras que el facturador ya cobra al 50%. Hay que decidir cuál es el precio oficial.

---

## 6. Orden de ejecución propuesto

```mermaid
flowchart TD
    F0["Fase 0: Decisiones (NIT, hosting, enlace, rebajas S6)"] --> F1["Fase 1: Base (README, NIT, S6, estructura de carpetas)"]
    F1 --> F2["Fase 2: Políticas y legal (texto + índice)"]
    F2 --> F3["Fase 3: BPMN por proceso y rol"]
    F3 --> F4["Fase 4: Agentes Markdown"]
    F4 --> F5["Fase 5: Portal interno"]
    F5 --> F6["Fase 6: Publicación con login, pruebas y push"]
```

Criterios de aceptación: todas las pruebas pasan, los `.bpmn` abren sin error en un validador, el portal no tiene enlaces rotos, ningún secreto en archivos, y el contenido legal e interno no es público.

---

## 7. Riesgos

| Riesgo | Mitigación |
| :--- | :--- |
| Políticas y textos legales genéricos no sustituyen asesoría jurídica | Marcarlos como borrador y revisarlos con un abogado |
| NIT equivocado en facturas | Confirmar antes de cambiar |
| Exposición de información interna | No publicar en Pages público |
| Volumen grande (≈12 BPMN, 11 políticas, 10 agentes) | Ejecutar por fases con revisión al cierre de cada una |
