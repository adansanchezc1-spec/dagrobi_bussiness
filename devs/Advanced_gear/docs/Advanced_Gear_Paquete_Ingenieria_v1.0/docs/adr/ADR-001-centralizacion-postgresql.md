# ADR-001: PostgreSQL como núcleo de datos
**Estado:** Propuesto · **Fecha:** diciembre de 2026

## Contexto
Advanced Gear necesita centralizar datos relacionados de clientes, oportunidades, servicios, proveedores, activos, colaboradores, documentos, indicadores, aprobaciones y evidencias; además requiere trazabilidad y actualizaciones rápidas.

## Decisión
Adoptar PostgreSQL como base relacional principal para los dominios que sean propiedad de la nueva plataforma. Mantener Odoo y Buk como sistemas maestros de las entidades que se acuerde conservar allí. Implementar sincronización mediante adaptadores y eventos.

## Alternativas
- Firebase/Firestore como base central.
- Supabase como plataforma gestionada sobre PostgreSQL.
- PostgreSQL administrado directamente en la nube elegida.

## Consecuencias
- Integridad relacional, transacciones y reporting consistente.
- Requiere diseño de ownership, integraciones y operación de PostgreSQL.
- Supabase puede evaluarse como servicio gestionado, pero no se permitirá bypass de backend para reglas de negocio.
- Firebase no se adopta como registro maestro corporativo.
- Realtime se resuelve principalmente con WebSocket/SSE + outbox/RabbitMQ.
