# Arquitectura Técnica del Frontend, Sistema de Diseño y QA — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN → DEVELOPMENT → CONTROL` |
| **Skills Activas** | `UX Lead (Staff Frontend Engineer)` · `02-architecture` · `04-testing` |
| **Alineación Backend** | `docs/04-architecture/architecture.md` (Java 21 + Spring Boot `/api/v1/*` + WebSocket/SSE) |

---

## 1. Stack Tecnológico Frontend y Justificación

| Capa | Tecnología Elegida | Justificación Técnica (SOLID / Rendimiento / Mantenibilidad) |
|---|---|---|
| **Core UI & Lenguaje** | **React 19 + TypeScript (strict)** + **Vite** | Tipado estricto de contratos OpenAPI, ecosistema maduro, HMR ultrarrápido y code-splitting nativo por ruta/módulo. |
| **Estilos y Design Tokens** | **CSS Custom Properties (`@layer`) + Tailwind CSS v4** | Sistema de tokens semánticos claro/oscuro sin estilos inline ni números mágicos; bundle CSS mínimo. |
| **Primitivas Accesibles** | **Radix UI / shadcn/ui** | Diálogos, menús, tabs, selects, popovers y tooltips con soporte WCAG 2.2 AA, foco gestionado y teclado de fábrica. No reinventar primitivas. |
| **Enrutamiento** | **React Router v7** (o TanStack Router) | Rutas protegidas por RBAC, lazy-loading por módulo y **la URL como fuente de verdad** para filtros, ordenamiento y paginación. |
| **Estado del Servidor** | **TanStack Query (React Query)** | Caché declarativa, revalidación automática, optimistic UI controlada, manejo unificado de `loading/error/empty` e invalidación vía WebSocket/SSE. |
| **Formularios y Validación** | **React Hook Form + Zod** | Validación tipada al salir del campo (`onBlur`), cero pérdida de datos escritos, esquemas reutilizables para formatos `COM-F`, `OP-F`, `QHSE-F`. |
| **Tablas y Gráficos** | **TanStack Table + TanStack Virtual + Recharts/ECharts** | Tablas virtualizadas para miles de registros con encabezados fijos, selección múltiple y filtros URL; gráficos accesibles con tabla alternativa. |
| **Tiempo Real y Offline Campo** | **SSE / WebSocket nativo + IndexedDB (`idb`) + PWA Service Worker** | Cumple `RNF-003` (< 2–5 s en notificaciones BPMN) y resiliencia offline para formularios Pre-Job/Post-Job en pozo. |
| **Localización (i18n)** | **`Intl` nativo (`es-CO`) + i18next** | Moneda `COP $1.250.000`, fechas `23 dic 2026`, separadores colombianos y preparación para inglés técnico si se expande. |

---

## 2. Arquitectura Modular del Código Frontend (Alineada al Backend Hexagonal)

Se aplica **Feature-Sliced / Modular Domain Architecture** respetando estrictamente la regla de dependencia: `features/` nunca importan de otras `features/` directamente; se comunican vía `shared/` o la URL.

```text
frontend/
├── src/
│   ├── app/                      # Bootstrap, Router, Providers (Auth OIDC, Query, Theme, LiveEvents)
│   ├── design-system/            # Tokens CSS y componentes puros sin lógica de negocio
│   │   ├── tokens/               # colors.css, typography.css, spacing.css, themes.css (light/dark)
│   │   ├── primitives/           # Button, Input, Select, Dialog, Drawer, Badge, Toast, Skeleton
│   │   └── patterns/             # DataTable, FilterBar, KpiCard, ApprovalCard, EmptyState, Stepper
│   ├── shared/                   # Infraestructura compartida
│   │   ├── api/                  # Cliente HTTP tipado (OpenAPI), interceptores JWT/401/403, SSE client
│   │   ├── auth/                 # Guardias RBAC/ABAC de UI (informativas; la seguridad real vive en backend)
│   │   ├── offline/              # Cola de sincronización IndexedDB para formularios de campo
│   │   └── formatters/           # formatCOP(), formatDateCO(), formatNIT()
│   ├── features/                 # 1 carpeta por dominio del backend (lazy-loaded)
│   │   ├── inbox-bpmn/           # SCR-003, SCR-005 (Bandeja de tareas y aprobaciones)
│   │   ├── commercial/           # M01: SCR-006..009
│   │   ├── operations/           # M02: SCR-010..013 (incluye modo campo móvil/offline)
│   │   ├── procurement/          # M03: SCR-014..016
│   │   ├── people/               # M04: SCR-017
│   │   ├── qhse/                 # M05: SCR-018..019
│   │   ├── analytics/            # M06: SCR-022..023
│   │   ├── finance/              # M07: SCR-020
│   │   ├── documents/            # M08: SCR-021
│   │   ├── pqr/                  # M09: SCR-024
│   │   ├── executive/            # M10: SCR-025
│   │   ├── ai-assistant/         # T02: SCR-026 (Drawer RAG + tarjetas de confirmación humana)
│   │   └── admin/                # TI: SCR-027..028
│   └── portals/                  # Superficies externas con bundle y layout segregados
│       ├── public-web/           # SCR-029, SCR-030, SCR-032 (Chatbot público, Lead Ley 1581, PQR)
│       └── supplier-portal/      # SCR-031 (Carga documental por enlace seguro)
```

---

## 3. Arquitectura de Tokens CSS (Fuente Única de Verdad)

Todos los prototipos (desde Nivel 2) y el código productivo de React comparten exactamente los mismos nombres de variables CSS semánticas:

```css
@layer tokens {
  :root {
    /* Marca Advanced Gear (Accesible AA) */
    --brand-pure: #ff0000;
    --brand-primary: #cc0000;
    --brand-primary-hover: #a30000;
    --brand-subtle: #fff1f1;

    /* Superficies y Neutros (Modo Claro) */
    --bg-canvas: #f5f6f7;
    --bg-surface: #ffffff;
    --bg-rail: #111214;
    --text-primary: #111214;
    --text-secondary: #4b5058;
    --border-default: #d4d7dc;
    --border-interactive: #8c929c;

    /* Semánticos (Color nunca como único indicador) */
    --status-success: #0f7b45;
    --status-warning: #a15c07;
    --status-danger: #b42318;
    --status-info: #175cd3;

    /* Escala 4px, Radios y Movimiento */
    --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
    --space-6: 24px; --space-8: 32px; --space-12: 48px;
    --radius-sm: 4px; --radius-md: 8px; --radius-lg: 12px;
    --duration-fast: 150ms; --duration-normal: 200ms;
    --ease-standard: cubic-bezier(0.2, 0, 0, 1);
  }

  [data-theme="dark"] {
    --brand-primary: #e52424;
    --brand-primary-hover: #ff3b3b;
    --brand-subtle: #2b1416;
    --bg-canvas: #0b0c0e;
    --bg-surface: #15171a;
    --bg-rail: #090a0c;
    --text-primary: #f3f4f6;
    --text-secondary: #a1a7b3;
    --border-default: #2d3139;
    --border-interactive: #58606e;
  }
}
```

---

## 4. Matriz Obligatoria de Estados de Componentes

Ningún componente se considera terminado (Definition of Done) si no implementa y documenta en **Storybook** los 9 estados:

| Componente Crítico | Default | Hover | Focus-Visible | Active | Disabled | Loading | Error | Vacío | Éxito |
|---|---|---|---|---|---|---|---|---|---|
| **Botón Primario / Secundario** | ✅ | ✅ | Anillo 2px + offset 2px | ✅ | Opacidad + `aria-disabled` | Spinner + texto `"Guardando..."` | Reintento claro | N/A | Feedback toast |
| **Input / Select / Date** | Etiqueta arriba | Borde oscurecido | Anillo foco 3:1 | ✅ | Fondo neutro bloqueado | Skeleton en carga | Icono + mensaje bajo campo | Placeholder solo ejemplo | Check discreto en validación async (NIT) |
| **DataTable (Maestros/Órdenes)** | Encabezado fijo | Fila resaltada | Foco celda/acción | Fila seleccionada | Acciones sin permiso ocultas/tooltip | Skeleton de filas | Banner + botón "Reintentar" | Guía + CTA primario | Toast tras acción masiva |
| **Tarjeta de Confirmación IA** | Resumen estructurado | ✅ | Botones accesibles | ✅ | Bloqueado en acciones prohibidas (`RN-07`) | Streaming controlado | Error amigable + handoff | Sugerencias de consulta | Enlace directo al registro creado |

---

## 5. Presupuestos de Rendimiento y Estándar de Accesibilidad (WCAG 2.2 AA)

### 5.1 Presupuestos de Rendimiento (P75 en Móvil Gama Media + Red 4G Lenta)
- **LCP (Largest Contentful Paint):** `≤ 2,5 s` (fuentes con `font-display: swap` y subset `latin`, imágenes AVIF/WebP con `width`/`height` declarados).
- **INP (Interaction to Next Paint):** `≤ 200 ms` (tablas virtualizadas, debounce en búsqueda, sin re-renders globales).
- **CLS (Cumulative Layout Shift):** `≤ 0,1` (skeletons con dimensiones exactas, cero banners tardíos que empujen contenido).
- **Presupuesto JS inicial:** `≤ 180 KB` gzipped para el shell inicial; cada módulo (`M01`–`M10`) cargado bajo demanda (*code splitting*).

### 5.2 Lista de Verificación de Accesibilidad (WCAG 2.2 AA — `RNF-015`)
- [ ] Landmarks semánticos (`<header>`, `<nav>`, `<main>`, `<aside>`, `<footer>`) y **Skip Link** (`"Saltar al contenido principal"`).
- [ ] Jerarquía de encabezados estricta (`h1` único por vista → `h2` → `h3`).
- [ ] `<button>` exclusivamente para acciones; `<a>` exclusivamente para navegación.
- [ ] Operación **100% con teclado** (`Tab`, `Shift+Tab`, `Enter`, `Escape`, flechas en menús/tabs) sin trampas de foco.
- [ ] Gestión de foco al abrir/cerrar modales, drawers (Asistente IA) y cambiar de ruta.
- [ ] `aria-live="polite"` para toasts/actualizaciones SSE y `aria-live="assertive"` para errores críticos y alertas QHSE.
- [ ] Contraste `≥ 4.5:1` en texto normal, `≥ 3:1` en texto grande y componentes UI; **reflow completo a 320 px** y zoom al 200% sin scroll horizontal accidental.
- [ ] Objetivos táctiles `≥ 44×44 px` (`48×48 px` en flujos de campo).

---

## 6. Pirámide de Pruebas Frontend y Puertas de Calidad (CI/CD)

| Nivel de Prueba | Herramienta | Qué Verifica | Gate en CI/CD |
|---|---|---|---|
| **Estática y Contratos** | `TypeScript --noEmit` + `ESLint` + `Stylelint` + OpenAPI types | Cero tipos `any` en contratos, cero colores hardcodeados fuera de tokens. | Obligatorio en cada PR |
| **Componentes y Comportamiento** | **Vitest + React Testing Library** | Validaciones de formularios (`RN-08`, `RN-09`, Ley 1581), estados de carga/error/vacío y lógica de UI. | Cobertura `≥ 80%` en flujos críticos |
| **Accesibilidad Automatizada** | **vitest-axe / `@axe-core/playwright`** | Cero violaciones críticas o serias WCAG 2.2 AA en todas las pantallas y ambos temas (claro/oscuro). | `0` errores críticos/serios |
| **Visual y Estados** | **Storybook** | Catálogo vivo de todos los componentes y sus 9 estados en claro/oscuro. | Build limpio en PR |
| **Flujos Críticos E2E** | **Playwright** | Login → Bandeja BPMN → Conversión Comercial → Bloqueo Pre-Job → Confirmación IA → Portal Proveedor (320 px y 1280 px). | 100% verde antes de Release |
| **Rendimiento** | **Lighthouse CI** | Verificación continua de LCP, INP, CLS y peso del bundle. | Score Perf ≥ 90 / A11y ≥ 95 |
