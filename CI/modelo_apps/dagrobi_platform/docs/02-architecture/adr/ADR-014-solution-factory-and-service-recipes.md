# ADR-014: Fábrica de Soluciones por Recetas (v5.0) y Separación Consultor/Cliente

**Fecha**: 2026-12-14  
**Estado**: Propuesto (en revisión de Fase PLAN)  
**Fase PDCO**: `PLAN` | **Skill**: `02-architecture`

---

## Contexto

La arquitectura v4 acoplaba dos audiencias distintas dentro de Gradio (`/bi/studio/`): el consultor técnico que configura el sistema y el cliente final de negocio. Esto generaba sobre-abstracción, exigía conocimientos técnicos al cliente (`ClientSpec`, `slug`, `K-Means`, `Campo Canónico`) y sobrecargaba a Gradio con flujos multipantalla para los cuales no es óptimo.

## Decisión

Adoptar el patrón **Fábrica de Soluciones por Recetas (`ServiceRecipe` + `SolutionRegistry`)** sobre 4 *Bounded Contexts* independientes (`src/solutions/`):

1. `data_engineering` (Ingeniería de Datos: limpieza DAMA-BOK y diccionario automático).
2. `analytics_bi` (Analítica/BI: tablero ejecutivo instantáneo 80/20 + suite BI corporativa existente).
3. `data_science` (Ciencia de Datos: pronóstico, segmentación y factores clave en lenguaje de negocio).
4. `software_engineering` (Ingeniería de Software: levantamiento IEEE 830 y hub de entregas PDCO).

Separar estrictamente las superficies de presentación:
- **Gradio (`/bi/studio/`)**: Taller de 1 pantalla para el consultor (identidad, recomendador y activación ON/OFF de recetas por cliente).
- **Streamlit (`/bi/dash/`)**: App multipágina del cliente (`st.navigation` + tema claro nativo `.streamlit/config.toml`) que renderiza únicamente las recetas activas en lenguaje de negocio.

## Consecuencias

**Positivas**:
- Alta reutilización (OCP): cada nueva solución se programa una vez como `ServiceRecipe` y queda disponible para todos los clientes.
- Cero fricción para el cliente final: sube cualquier CSV/Excel y obtiene valor inmediato sin terminología técnica.
- Mantiene 100 % de compatibilidad con `src/bi_empresarial/`, PostgreSQL RLS y las 47 pruebas actuales.

**Trade-offs**:
- Introduce un nuevo paquete `src/solutions/` que debe mantener cobertura `>= 85 %` y cero acoplamiento con ORM o frameworks web.
