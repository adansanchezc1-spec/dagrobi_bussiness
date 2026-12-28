# ADR-002: Monolito Modular Hexagonal y Adaptadores Desacoplados de Herramientas del Cliente

- **Fecha:** 2026-12-24
- **Estado:** Propuesto (Actualizado v2.0)
- **Fase PDCO:** `PLAN → DEVELOPMENT`

## Contexto
La plataforma integra múltiples herramientas externas ya existentes en Advanced Gear (**Odoo, Microsoft 365, WhatsApp Business, Redes Sociales/Web y sistema RRHH por validar**) junto con 12 procesos de negocio y 5 subprocesos transversales. Microservicios prematuros aumentarían la complejidad operativa y de transacciones distribuidas sin carga que los justifique.

## Decisión
1. Implementar el backend como un **monolito modular** en **Java 21 + Spring Boot** con **arquitectura hexagonal (Ports & Adapters)**.
2. Aislar cada herramienta del cliente detrás de puertos pequeños (`OdooInventoryPort`, `OdooFinancePort`, `GraphMailPort`, `SharePointPort`, `WhatsAppPort`, `SocialLeadPort`, `EmployeeDirectoryPort`) dentro de `integrations/`.
3. Desplegar los workers consumidores de RabbitMQ (`SP-04`) de forma escalable e independiente del API web cuando la carga lo requiera.

## Consecuencias
- **Positivas:** Transacciones ACID locales, pruebas con Testcontainers rápidas, y protección total del dominio si cambia la versión de Odoo, el proveedor de WhatsApp o la decisión sobre Buk (`P-02`).
- **Trade-offs:** Requiere reglas de arquitectura automatizadas (ArchUnit) para impedir acoplamientos cruzados entre módulos.
