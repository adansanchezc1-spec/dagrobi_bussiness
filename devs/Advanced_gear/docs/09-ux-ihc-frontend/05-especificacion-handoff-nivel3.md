# Especificación de Entrega a Desarrollo (Handoff Nivel 3) — Advanced Gear OFS & Jarvis

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Handoff Nivel 3 · Alta Fidelidad) |
| **Fecha** | 2026-12-24 |
| **Prototipos HTML** | [1-baja.html](prototypes/1-baja.html) · [2-media.html](prototypes/2-media.html) · [3-alta.html](prototypes/3-alta.html) |
| **Archivo Figma** | https://www.figma.com/design/uCr4YnBYRs8FgZFipwhgVz (3 Páginas: Baja, Media y Alta Fidelidad) |

---

## 1. Identidad Final, Logo y Asistente **Jarvis**

- **Logotipo Oficial:** Vector SVG del monograma triangular **A+G** (`#FF0000` en vértice superior y diagonal derecha; `#101114` en modo claro / `#FFFFFF` en superficies oscuras para el cuerpo curvo "G"), acompañado de `ADVANCED GEAR` / `OILFIELD SERVICES`.
- **Par Tipográfico Mejorado (`font-display: swap`):**
  - **Títulos y UI Display:** `Plus Jakarta Sans` (`600`, `700`, `800`, tracking `-0.02em`).
  - **Cuerpo y Formularios:** `Inter` (`400`, `500`, `600`, `700`, base `16px`, interlineado `1.5`).
  - **Datos Técnicos y Moneda:** `JetBrains Mono` (`500`, `600`, `700`, `font-variant-numeric: tabular-nums` para códigos `OS-2026-045`, `QHSE-F-11`, NIT y `COP $`).
- **Nombre Oficial del Chatbot / Copiloto IA:** **Jarvis**
  - **Superficie 2 (Pública · `SCR-029`):** *Jarvis · Asistente Comercial 24/7* (solo datos públicos aprobados, handoff a asesor, filtro ACL = 0).
  - **Superficie 1 (Interna · `SCR-026`):** *Jarvis · Copiloto Interno* (Drawer persistente, citas RAG `pgvector`, tarjetas de borrador con confirmación humana `RN-07`).

---

## 2. Comparativa de los 3 Niveles Entregados

| Dimensión | Nivel 1 · Baja (`1-baja.html`) | Nivel 2 · Media (`2-media.html`) | Nivel 3 · Alta (`3-alta.html`) |
|---|---|---|---|
| **Objetivo** | Validar estructura, 6 hubs y alternativas A/B/C | Validar usabilidad, microcopy `es-CO` y flujo cliente → CRM | Validar percepción de marca, modo claro/oscuro, accesibilidad y handoff |
| **Colorimetría** | Escala de grises 1 px | Paleta neutra + `#CC0000` + 4 semánticos | Sistema completo `@layer tokens` **Modo Claro y Modo Oscuro propios** |
| **Tipografía** | Sistema / Monoespaciada | Sistema jerarquizada | `Plus Jakarta Sans` + `Inter` + `JetBrains Mono` (`tabular-nums`) |
| **Branding / IA** | Cajas `[LOGO]` y `[IA]` | SVG base + Asistente IA | **Logo oficial vectorizado A+G** + **Jarvis** público e interno + *Precision Bracket* |
| **Interacción** | Cambio de pantallas y Alt A/B/C | Formularios con validación, estados carga/vacío/error, Toast + Deshacer | Microinteracciones `150–220 ms`, `prefers-reduced-motion`, atajos `Ctrl+K` / `Esc`, tema conmutable |

---

## 3. Criterios de Aceptación para Implementación React + TypeScript

1. **Tokens Obligatorios:** Ningún componente en `frontend/src/` puede declarar colores hex sueltos; debe consumir las variables CSS definidas en `@layer tokens` de `3-alta.html`.
2. **Accesibilidad WCAG 2.2 AA:** Verificado contraste `≥ 4.5:1` en modo claro y oscuro, operación completa por teclado (`Tab`, `Enter`, `Escape`, `Ctrl+K`), objetivos táctiles `≥ 44×44 px` (`48×48 px` en `SCR-012`) y reflow a `320 px` sin scroll horizontal.
3. **Reglas de Negocio en UI:**
   - `SCR-030`: Bloqueo de envío sin consentimiento explícito Ley 1581 (`RN-02`).
   - `SCR-003`: Contexto completo (`CP-F-07` + verificación `RN-06`) visible junto al botón de aprobar.
   - `SCR-012`: Botón de despacho deshabilitado con explicación clara mientras exista bloqueo `RN-08` y persistencia offline en `IndexedDB`.
   - `SCR-026` (**Jarvis**): Toda acción de escritura exige clic explícito en `Confirmar y Guardar` (`RN-07`).
4. **Rendimiento:** `LCP ≤ 2.5 s`, `INP ≤ 200 ms`, `CLS ≤ 0.1`, bundle inicial `≤ 180 KB` gzipped.
