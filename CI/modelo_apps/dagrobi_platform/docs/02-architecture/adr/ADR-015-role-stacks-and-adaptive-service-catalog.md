# ADR-015: Catálogo de stacks por rol y módulos de servicio adaptables

**Fecha**: 2026-12-18  
**Estado**: Aceptado  
**Fase PDCO**: `PLAN → DEVELOPMENT`  
**Relacionado**: ADR-014 (Fábrica de Soluciones por Recetas)

## Contexto

El MOF define ocho cargos internos, con stacks descritos de forma desigual. La fábrica ya permite reutilizar recetas de servicio y activar módulos por cliente, pero no publica la relación entre las competencias de cada rol y las recetas que ese rol puede entregar, diseñar, validar u operar.

## Decisión

- Mantener un catálogo tipado y puro de perfiles para `DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI` y `HR-FIN`, separado de UI, API y persistencia.
- Describir para cada rol el propósito, stack frontend, backend, datos/analítica, herramientas de negocio, líneas de servicio y recetas compatibles.
- Establecer Figma y ChatGPT como herramientas comunes para diseñar y especificar interfaces. No son dependencias de ejecución. ChatGPT solo puede recibir información no sensible y aprobada; no se envían filas de clientes, PII, nómina ni datos contables.
- Usar los IDs de receta existentes como módulos reutilizables. La selección y activación por cliente sigue siendo declarativa en `ClientSpec.enabled_modules`; el catálogo de roles filtra y recomienda recetas, pero no cambia permisos ni crea código por cliente.
- Publicar los perfiles mediante `GET /api/v1/solutions/roles`; permitir filtrar `GET /api/v1/solutions/catalog?role_code=...` y `POST /api/v1/solutions/recommend` por rol. Todos conservan autenticación y el contexto tenant existente.
- Mantener los stacks basados en las tecnologías ya adoptadas por DagroBI. Un cambio de tecnología o incorporación de dependencias se tramita por ADR.

## Consecuencias

- Los equipos pueden consultar un perfil tecnológico uniforme por cargo y relacionarlo con los módulos que presta a clientes.
- Los módulos siguen siendo implementados una vez y configurados por tenant mediante las fronteras existentes.
- La lista de recetas compatibles es una recomendación de asignación de trabajo; no sustituye la autorización del servicio, los acuerdos de tratamiento de datos ni las puertas de calidad.
- La incorporación de un nuevo cargo o receta requiere actualizar el catálogo y su relación declarativa, sin acoplar los motores de receta con el directorio de personal.
