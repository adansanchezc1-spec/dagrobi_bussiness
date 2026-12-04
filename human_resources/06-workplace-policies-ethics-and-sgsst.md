# Reglamento de Trabajo, Código de Ética Científica, Convivencia Laboral y Sistema `SG-SST` · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Marco Legal Colombiano e Internacional**: Código Sustantivo del Trabajo (CST) · Ley 2101 de 2021 (Jornada 42 h) · Ley 2191 de 2022 (Desconexión Laboral) · Ley 1010 de 2006 (Acoso Laboral) · Decreto 1072 de 2015 y Resolución 0312 de 2019 (`SG-SST`) · Ley 1581 de 2012 (Habeas Data) · ISO/IEC 27001:2022 · ISO/IEC 42001:2023  
**Fase PDCO**: `CONTROL → OPERATIONS`  
**Fecha**: `2026-11-30`  

---

## 1. Código de Ética Profesional y Científica de DagroBI

El activo más valioso de **DagroBI (StatsFirm Colombia)** es la confianza técnica que comercializadores mayoristas, agroindustrias y gremios depositan en nuestros datos y modelos. Por ello, todo miembro del equipo se compromete por escrito a cumplir los **5 Mandatos Éticos Innegociables**:

1. **Prohibición Absoluta de Fabricar o Alterar Datos (*Zero-Synthetic-Fallback Policy*)**:
   - Está terminantemente prohibido inventar registros, rellenar series caídas con números aleatorios, presentar un período histórico como dato del día o eliminar *outliers* legítimos para forzar que una gráfica o regresión "se vea mejor".
2. **Integridad en Pruebas Estadísticas y Modelos Predictivos (*No p-Hacking*)**:
   - Ningún Científico de Datos (`CI`), Consultor (`PF`) o Analista (`BI`) puede omitir las pruebas previas de normalidad (Shapiro-Wilk) y homocedasticidad (Levene) ni manipular el nivel de significancia ($\alpha$) para declarar un arbitraje interplaza o un pronóstico como significativo cuando la evidencia no lo respalda.
3. **Honestidad Comercial en Costos y Ahorros FinOps**:
   - Ningún Responsable de Cuenta (`DA`) o Consultor FinOps (`PF`) puede publicar o prometer cifras de ahorro sin que estas hayan sido verificadas contra la línea base de datos autorizados por el cliente (`QG-2` y `QG-5`).
4. **Respeto a la Independencia del `Data Steward (DS)` y del Par Revisor (`QG-3`)**:
   - Se considera falta grave presionar a un `Data Steward` o a un par revisor para que apruebe un entregable que no cumple los estándares DAMA-DMBOK 2, PEP 8, SOLID o WCAG 2.2 AA.
5. **Secreto Profesional y Soberanía de Datos del Cliente (Ley 1581 de 2012)**:
   - Los datasets privados, facturas de compra, listas de proveedores y estructuras de costos entregados por un cliente bajo los servicios `S1` a `S5` son estrictamente confidenciales; jamás se comparten con terceros ni se cruzan para beneficiar a competidores.

---

## 2. Política de Jornada Laboral, Trabajo Remoto y Desconexión Laboral

### 2.1 Jornada Laboral Ordinaria (Ley 2101 de 2021)
- **Duración Máxima Semanal**: **42 horas semanales**, distribuidas de lunes a viernes (o lunes a sábado en turnos coordinados de soporte comercial de la mesa B2B), respetando siempre un día completo de descanso obligatorio remunerado.
- **Bloques de Sincronización (*Core Hours*)**:
  - **Reunión Diaria de Sincronización (*Daily Standup* — 15 minutos)**: `08:30 AM – 08:45 AM COT` para revisar avances de encargos y estado de las puertas `QG-1` a `QG-5`.
  - **Bloque de Trabajo Profundo (*Deep Work* sin reuniones)**: `09:00 AM – 12:30 PM COT` reservado para programación en Python/SQL, modelado matemático y diseño BPMN/BI.

### 2.2 Derecho a la Desconexión Laboral (Ley 2191 de 2022)
- Salvo turnos programados de guardia operativa (`On-Call DataOps` ante incidentes de severidad crítica `SEV-1`), ningún colaborador está obligado a responder mensajes de WhatsApp, correos o llamadas fuera de su jornada laboral, durante sus vacaciones o en días festivos.

---

## 3. Comité de Convivencia Laboral y Prevención del Acoso (Ley 1010 de 2006 y Resolución 2646 de 2008)

1. **Conformación Bipartita**: Integrado por representantes del empleador y representantes elegidos por votación secreta de los trabajadores, con reuniones ordinarias trimestrales (y extraordinarias cuando se requiera).
2. **Canal Confidencial de Escucha y Denuncia**: Todo colaborador cuenta con un canal directo y reservado ante `HR-FIN` y el Comité de Convivencia para reportar cualquier conducta que afecte la dignidad humana, garantizando cero represalias, confidencialidad y resolución en menos de 15 días hábiles.
3. **Cultura de Crítica al Código/Modelo, Nunca a la Persona**: En las revisiones técnicas `QG-2` y `QG-3`, toda observación debe redactarse en términos constructivos, objetivos y referenciados a estándares técnicos (PEP 8, SOLID, DAMA-DMBOK 2, ISO).

---

## 4. Sistema de Gestión de Seguridad y Salud en el Trabajo (`SG-SST` — Decreto 1072 de 2015 y Resolución 0312 de 2019)

Aunque DagroBI es una compañía de base tecnológica y consultoría intelectual (clasificada principalmente en **Riesgo I — ARL** para labores remotas/oficina y **Riesgo II/III** para visitas técnicas a centrales mayoristas o plantas agroindustriales), implementa el ciclo **PHVA / PDCO del SG-SST**:

```mermaid
flowchart LR
    P["1. PLANEAR (PLAN)<br/>Matriz IPERC de Peligros,<br/>Evaluación Inicial 0312<br/>y Plan Anual SST"] --> H["2. HACER (DEVELOPMENT)<br/>Exámenes Ocupacionales,<br/>Ergonomía Remota, Pausas<br/>y Protocolo Visitas B2B"]
    H --> V["3. VERIFICAR (CONTROL)<br/>Indicadores de Frecuencia,<br/>Severidad, Ausentismo y<br/>Auditoría Anual SST"]
    V --> A["4. ACTUAR (OPERATIONS)<br/>Acciones Correctivas,<br/>Preventivas y Mejora<br/>Continua del SG-SST"]
```

### 4.1 Matriz de Identificación de Peligros, Evaluación y Control de Riesgos (`IPERC`)

| Factor de Riesgo | Fuente Generadora en DagroBI | Cargos Expuestos | Controles Preventivos Obligatorios |
|---|---|---|---|
| **1. Biomecánico (Postura prolongada y movimiento repetitivo)** | Trabajo frente a computador durante desarrollo de código, modelado estadístico y diseño de tableros. | Todos (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`) | • Silla ergonómica con soporte lumbar y pantalla a la altura de los ojos.<br/>• **Pausas activas obligatorias de 10 minutos** cada 2 horas de trabajo continuo. |
| **2. Físico (Fatiga visual por pantallas)** | Lectura intensiva de código, tablas de datos y visualización gráfica. | Todos | • Uso del sistema de contraste perceptual **OKLCH** (WCAG 2.2 AA), filtro de luz azul y regla visual **`20-20-20`** (cada 20 min mirar a 20 pies durante 20 segundos). |
| **3. Psicosocial (Carga mental y plazos de entrega B2B)** | Alta exigencia cognitiva en modelos matemáticos, cierres de Sprints Express y atención de clientes. | Todos | • Límite estricto de 42 h/semana, respeto a la desconexión laboral (Ley 2191), batería de riesgo psicosocial anual y distribución equilibrada de encargos. |
| **4. Locativo y de Tránsito (En visitas técnicas a clientes B2B)** | Desplazamientos ocasionales a centrales de abasto (Corabastos, Cavasa, Medellín) o plantas procesadoras durante levantamientos `S1/S5`. | `DA`, `PF`, `BI`, `DIR` | • Reporte previo de desplazamiento a `HR-FIN` y ARL.<br/>• Uso obligatorio de **Elementos de Protección Personal (`EPP`)** exigidos por la planta del cliente (botas de seguridad, casco, cofia, chaleco reflectivo). |

### 4.2 Indicadores Mínimos del `SG-SST` (Resolución 0312 de 2019)
- **Frecuencia de Accidentalidad Laboral**: Meta $= 0$ accidentes de trabajo en el año.
- **Severidad de Accidentalidad**: Meta $= 0$ días perdidos por accidente laboral.
- **Cumplimiento del Plan Anual de Trabajo SST y Capacitaciones**: Meta $\ge 95\%$ de ejecución verificada trimestralmente por `HR-FIN` y `DIR`.
