# Auditoría de Branding, Assets y Dirección Visual — Advanced Gear OFS

| Campo | Valor |
|---|---|
| **Empresa** | Advanced Gear Oilfield Services S.A.S. (`advancedgear.com.co`) |
| **Fecha de Auditoría** | 2026-12-23 |
| **Fuentes Verificadas** | Sitio oficial `https://www.advancedgear.com.co` (`/`, `/nosotros/`, `/servicios/`, `/productos/`, `/contactanos/`), logo corporativo suministrado y `docs/04-architecture/architecture.md`. |
| **Fase PDCO** | `PLAN → DEVELOPMENT` · **Rol:** `UX Lead` |

---

## 1. Inventario de Assets y ADN de Marca (Hallazgos Verificados)

### 1.1 Identidad Corporativa y Posicionamiento
- **Razón social:** Advanced Gear Oilfield Services S.A.S. (Bogotá D.C., Colombia; operaciones y trayectoria en Colombia, Ecuador, Bolivia, México, Qatar, Emiratos Árabes y Angola).
- **Eslogan oficial:** `"We make the difference"`.
- **Certificaciones y respaldo:** `NTC ISO 9001`, `NTC ISO 14001`, `NTC ISO 45001` y estándar `NORSOK`.
- **Líneas de servicio reales:**
  1. **Completamiento de Pozos** (*Well Completion*: válvulas, packers, camisas, jars, memory gauges).
  2. **Intervención de Pozos** (*Workover*: pruebas de integridad, pruebas selectivas, abandonos).
  3. **Adquisición de Datos** (*Data Acquisition / Well Testing*: Drawdown, Build Up, Injection, Fall off Tests, TCP & DST, gradientes P&T).
- **Portafolio técnico (16 herramientas de fondo):** `Gauge Carrier`, `Memory Gauge`, `Choke Absorber`, `Instrument Hanger`, `Lock Mandrel`, `Blanking Plug`, `Standing Valve`, `N-Test Tool`, `Blanking Plug FWG`, `Cement Retainer`, `EM Setting Tool`, `Bridge Plug`, `RBP-Packer`, `TST-1 Packer`, `PR-3 Packer`, `ADL-1`.
- **Tono de voz:** Ingeniería B2B precisa, confiable y sobria en español de Colombia, integrada naturalmente con terminología técnica estándar del sector Oil & Gas (*Pre-Job*, *Post-Job*, *Well Testing*, *Data Acquisition*, *QHSE*).

### 1.2 Assets Oficiales Inventariados (`advancedgear.com.co`)

| Tipo de Asset | URL / Referencia Oficial | Características Visuales | Uso Recomendado en la Plataforma |
|---|---|---|---|
| **Isotipo (A+G)** | `logo-advance_Mesa-de-trabajo-1.png` (archivo suministrado + `/wp-content/uploads/2023/06/cropped-logo-advance_Mesa-de-trabajo-1.png`) | Monograma triangular geométrico: vértice superior y diagonal derecha en rojo `#FF0000`, cuerpo curvo interior "G" en negro `#000000`, vértices suavemente redondeados. | Favicon, barra lateral colapsada, avatar corporativo, pantalla de carga y sello en reportes PDF. |
| **Imagotipo Horizontal** | `/wp-content/uploads/2024/06/Copia-de-Dia-mundial-de-la-eficiencia-energetica-1.png` | Isotipo A+G a la izquierda + `ADVANCED GEAR` (negro) / `OILFIELD SERVICES` (rojo). | Cabecera principal de escritorio, pantalla de Login y Portal Público/Proveedores. |
| **Textura de Fondo Oscuro** | `/wp-content/uploads/2023/08/fondo-inicio.png` | Trama geométrica sutil sobre negro profundo `#0A0A0B`. | Fondo sutil en Login, modo oscuro ejecutivo y encabezados del portal público. |
| **Fotografía de Campo** | Video hero + `/servicios/*.jpg` (`completamiento-pozos.jpg`, `intervencion-pozos.jpg`, `adquicision-datos-scaled.jpg`) | Ingenieros en campo con chaquetas rojo/negro, cascos blancos con isotipo, equipos de boca de pozo y curvas de presión/temperatura en portátil. | Exclusivamente en Portal Público, Login y onboarding; **nunca** como fondo detrás de tablas o formularios operativos. |
| **Redes Sociales** | LinkedIn (`/company/advanced-gear-ofs/`), Instagram (`@advancedgearofs`), Facebook | Enlaces institucionales verificados. | Pie de página del Portal Público y Chatbot externo. |

---

## 2. Auditoría Crítica del Branding Actual (Fricciones de Usabilidad y WCAG)

Como UX Lead, conservar la marca **no significa copiar los problemas técnicos del sitio actual ni de los formatos de Office**:

| Hallazgo Actual | Problema Técnico / UX | Decisión de Ingeniería de Diseño |
|---|---|---|
| **Rojo puro `#FF0000` en textos y botones** | Sobre fondo blanco `#FFFFFF`, `#FF0000` solo alcanza **3.99:1** de contraste (falla **WCAG 2.2 AA**, que exige `≥ 4.5:1` para texto normal). Además, el rojo puro saturado fatiga la vista en jornadas de 8 horas y se confunde con errores destructivos. | **Evolución accesible:** Mantener `#FF0000` únicamente en el isotipo, filetes decorativos (*Precision Bracket*) e indicadores gráficos grandes (`≥ 3:1`). Para botones primarios, enlaces y texto de marca en modo claro, usar **Crimson 600 `#CC0000` (5.89:1 sobre blanco)** y **Crimson 700 `#A60000` (7.94:1)** en hover/texto pequeño. |
| **Tipografía `Calibri` en `architecture.md` y 3 fuentes en web (`Roboto`, `Raleway`, `Open Sans`)** | `Calibri` es propietaria de Windows/Office (no carga en Android/macOS/Linux) y 3 familias web aumentan peso y rompen consistencia. | Unificar en **2 familias abiertas y técnicas**: `Plus Jakarta Sans` (títulos y UI geométrica moderna que dialoga con el isotipo) + `Inter` (lectura densa en tablas y formularios) + `JetBrains Mono` (solo para códigos de documento `OP-F-05`, NITs, IDs de orden y cifras con `tabular-nums`). |
| **Rosado `#FFAFAF` para alertas preventivas** | Bajo contraste con texto blanco y semánticamente ambiguo (parece error suave, no advertencia preventiva). | Reemplazar por una escala semántica completa de 4 estados: **Éxito (Esmeralda)**, **Alerta/Prevención (Ámbar industrial)**, **Error/Crítico (Rojo oscuro con icono)** e **Información (Azul acero)**. El color **nunca** será el único indicador. |
| **Botones con radio `0px` y hover negro invertido brusco** | Estética demasiado rígida en interfaces densas; el cambio brusco rojo→negro en hover distrae en formularios largos. | Lenguaje de formas **industrial-preciso**: radios contenidos (`4px` en inputs/botones, `8px` en tarjetas, `12px` en modales) y transiciones sobrias de `180ms`. |

---

## 3. Dirección Visual Oficial (Obligatoria para el Nivel 3 y Producción)

### 3.1 Personalidad de Marca (3 Adjetivos)
1. **Precisa:** Ingeniería de campo petrolero; datos exactos, alineación milimétrica, cero ruido ornamental.
2. **Confiable:** Autoridad técnica respaldada por ISO 9001/14001/45001 y NORSOK; claridad absoluta en aprobaciones y trazabilidad.
3. **Resuelta:** Acción rápida y sin fricción, tanto en un escritorio en Bogotá como bajo el sol en una locación de pozo.

### 3.2 Elemento Distintivo y Memorable (*Brand Signature*)
> **El "Precision Bracket" Rojo (`┌`)**: Derivado directamente del encuadre en escuadra roja del hero de `advancedgear.com.co` y la geometría angular del isotipo A+G. Se manifiesta como una línea de acento precisa de `2px–3px` en el borde superior-izquierdo de encabezados de módulo, tarjetas KPI prioritarias y estados activos de navegación. Hace reconocible a Advanced Gear al instante sin caer en degradados genéricos ni recargar la pantalla.

### 3.3 Sistema Tipográfico (Escala Modular 1.2 — Base 16 px)

| Token | Uso | Familia | Tamaño (`clamp`) | Peso | Interlineado | Notas |
|---|---|---|---|---|---|---|
| `--text-display` | Títulos de portada / KPI hero | `Plus Jakarta Sans` | `clamp(1.75rem, 2.2vw, 2.25rem)` (28–36 px) | 700 | 1.15 | Tracking `-0.02em` |
| `--text-h1` | Título de pantalla (`<h1>`) | `Plus Jakarta Sans` | `clamp(1.375rem, 1.6vw, 1.75rem)` (22–28 px) | 700 | 1.25 | Máx. 1 por pantalla |
| `--text-h2` | Secciones y encabezados de panel | `Plus Jakarta Sans` | `1.25rem` (20 px) | 600 | 1.3 | |
| `--text-h3` | Subtítulos de tarjetas / modales | `Plus Jakarta Sans` | `1.0625rem` (17 px) | 600 | 1.35 | |
| `--text-body` | Texto general y formularios | `Inter` | `1rem` (16 px) | 400 / 500 | 1.5 | Longitud máx. 65 ch |
| `--text-sm` | Tablas densas, metadatos, ayudas | `Inter` | `0.875rem` (14 px) | 400 / 500 | 1.45 | Nunca menor a 12 px |
| `--text-mono` | Códigos (`OS-2026-045`), NIT, COP | `JetBrains Mono` | `0.875rem` (14 px) | 500 | 1.4 | `font-variant-numeric: tabular-nums` |

### 3.4 Paleta de Color y Contraste Verificado (WCAG 2.2 AA)

#### Modo Claro (Operación Diurna / Campo bajo Sol)
| Rol Semántico | Token CSS | Hex | Uso Principal | Contraste Verificado |
|---|---|---|---|---|
| **Marca (Isotipo / Filete)** | `--brand-pure` | `#FF0000` | Solo isotipo, `Precision Bracket` y bordes ≥ 3px | `3.99:1` sobre `#FFFFFF` (solo gráfico) |
| **Acción Primaria** | `--brand-600` | `#CC0000` | Botón primario, enlaces activos, foco de marca | **`5.89:1`** con texto `#FFFFFF` ✅ AA |
| **Acción Primaria Hover** | `--brand-700` | `#A30000` | Hover/Active de botón primario y texto destacado | **`8.12:1`** sobre `#FFFFFF` ✅ AAA |
| **Superficie Sutil Marca** | `--brand-50` | `#FFF1F1` | Fondo de ítem activo en navegación / badge suave | **`7.4:1`** con texto `#A30000` ✅ AAA |
| **Fondo App (Canvas)** | `--bg-canvas` | `#F5F6F7` | Fondo base del área de trabajo | Separación limpia con tarjetas |
| **Superficie Tarjeta** | `--bg-surface` | `#FFFFFF` | Tarjetas, tablas, modales, barra superior | Base neutra |
| **Barra Lateral Oscura** | `--bg-rail` | `#111214` | Rail de navegación corporativa (ancla visual negra) | **`18.6:1`** con texto `#FFFFFF` ✅ AAA |
| **Texto Principal** | `--text-primary` | `#111214` | Títulos, valores KPI, celdas principales | **`18.6:1`** sobre `#FFFFFF` ✅ AAA |
| **Texto Secundario** | `--text-secondary` | `#4B5058` | Etiquetas secundarias, descripciones, timestamps | **`8.1:1`** sobre `#FFFFFF` ✅ AAA |
| **Borde / Divisor** | `--border-default` | `#D4D7DC` | Líneas de tabla, contornos de inputs (`#8C929C` en borde interactivo `≥ 3.1:1`) | Cumple contraste UI 3:1 ✅ |
| **Éxito (Conformidad)** | `--status-success` | `#0F7B45` (bg `#E9F7EF`) | Orden cerrada, certificado vigente, eficacia OK | **`5.25:1`** sobre `#FFFFFF` ✅ AA |
| **Alerta (Prevención/SLA)** | `--status-warning` | `#A15C07` (bg `#FEF5E7`) | Documento por vencer (30 d), SLA próximo | **`5.14:1`** sobre `#FFFFFF` ✅ AA |
| **Error (Crítico/Bloqueo)** | `--status-danger` | `#B42318` (bg `#FEF3F2`) | Bloqueo Pre-Job, incidente crítico, error de campo | **`6.24:1`** sobre `#FFFFFF` ✅ AA |
| **Información (Proceso)** | `--status-info` | `#175CD3` (bg `#EFF8FF`) | En revisión, sincronizado Odoo/Buk, cita RAG | **`6.02:1`** sobre `#FFFFFF` ✅ AA |

#### Modo Oscuro (No Invertido — Diseñado para Salas de Control y Turnos Nocturnos)
| Rol Semántico | Token CSS | Hex | Contraste Verificado |
|---|---|---|---|
| **Fondo App (Canvas)** | `--bg-canvas` | `#0B0C0E` | Superficie profunda sin negro puro agresivo |
| **Superficie Tarjeta** | `--bg-surface` | `#15171A` | Elevación por tono, no por sombras pesadas |
| **Superficie Elevada** | `--bg-elevated` | `#1E2126` | Modales, popovers, encabezados de tabla |
| **Texto Principal** | `--text-primary` | `#F3F4F6` | **`16.2:1`** sobre `#15171A` ✅ AAA |
| **Texto Secundario** | `--text-secondary` | `#A1A7B3` | **`7.1:1`** sobre `#15171A` ✅ AAA |
| **Acción Primaria** | `--brand-500` | `#E52424` | **`5.1:1`** sobre `#15171A` ✅ AA (texto botón `#FFFFFF` `4.6:1`) |
| **Borde / Divisor** | `--border-default` | `#2D3139` | Separación nítida sin halos |

### 3.5 Lenguaje de Formas, Densidad, Iconos y Movimiento
- **Espaciado:** Escala estricta de `4px` (`4, 8, 12, 16, 24, 32, 48, 64`).
- **Radios:** `4px` (botones, inputs, badges), `8px` (tarjetas, paneles), `12px` (modales, drawers), `9999px` (solo avatares y puntos de estado en vivo).
- **Sombras:** Mínimas y funcionales (`--shadow-sm` para tarjetas interactivas, `--shadow-md` para dropdowns/modales); la jerarquía se construye con espacio en blanco y contraste, no con cajas apiladas.
- **Densidad adaptativa:**
  - *Oficina / Tablas de gestión:* Compacta-equilibrada (filas de `44px`, información escaneable).
  - *Campo / Móvil (`< 768px`):* Cómoda-táctil (objetivos mínimos `48×48 px`, botones de acción en zona del pulgar).
- **Iconografía:** Librería única **Lucide Icons** (trazo uniforme `1.75px`, SVG en línea, siempre acompañados de etiqueta visible o `aria-label`). Prohibido usar emojis como iconos de interfaz.
- **Movimiento:** `150ms–220ms` con curva `cubic-bezier(0.2, 0, 0, 1)` para transiciones de foco, drawers y toasts. Soporte obligatorio a `@media (prefers-reduced-motion: reduce)`.
