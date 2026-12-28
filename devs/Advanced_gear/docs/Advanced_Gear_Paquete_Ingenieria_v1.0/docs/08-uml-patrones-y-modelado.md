# Documento 08. UML, diseño y patrones
**Versión 1.0 · Guía de diseño**

## 1. Vistas UML a mantener
1. Casos de uso por actor y módulo.
2. Diagrama de clases del modelo de dominio.
3. Diagrama de componentes por módulo y adaptadores.
4. Secuencia lead-to-service y sincronización con Odoo.
5. Diagrama de despliegue.
6. Actividades/estados de órdenes, compras, documentos y acciones QHSE.
7. Paquetes y dependencias permitidas.

## 2. Arquitectura de software
Monolito modular inicialmente, con límites explícitos por dominio y arquitectura hexagonal:
- Dominio: entidades, value objects, reglas e invariantes.
- Aplicación: casos de uso y orquestación.
- Puertos: interfaces de persistencia, mensajería y sistemas externos.
- Adaptadores: PostgreSQL, Odoo, Graph, Buk, WhatsApp, BPM y proveedor IA.
Evitar microservicios prematuros. Extraer servicios solo cuando haya razones de escala, autonomía de despliegue o aislamiento.

## 3. Principios SOLID
- SRP: una responsabilidad por módulo/clase.
- OCP: extender reglas mediante estrategias/configuración donde sea estable.
- LSP: implementaciones intercambiables respetan contratos.
- ISP: interfaces pequeñas y específicas.
- DIP: dominio depende de abstracciones, no SDKs externos.

## 4. GRASP
Controller, Information Expert, Creator, Low Coupling, High Cohesion, Polymorphism, Pure Fabrication, Indirection y Protected Variations.

## 5. Patrones GoF candidatos
- Adapter: Odoo, Microsoft Graph, Buk, WhatsApp y LLM.
- Strategy: reglas de aprobación, cálculo de indicadores y políticas de sincronización.
- Factory Method: construcción de conectores o handlers según canal.
- Builder: generación de propuestas y documentos.
- Facade: servicios de aplicación para operaciones complejas.
- Decorator: métricas, auditoría y políticas transversales.
- Observer: publicación de eventos de dominio.
- Chain of Responsibility: validaciones y clasificación.
- State: ciclo de vida de órdenes, documentos y aprobaciones.
- Command: acciones auditables solicitadas por usuario/IA.
- Template Method: flujos repetibles de generación documental.

No introducir patrones si no reducen acoplamiento o complejidad. Evitar Singleton global para estado de negocio.

## 6. Eventos de dominio sugeridos
`LeadCaptured`, `OpportunityQualified`, `ProposalSubmitted`, `ServiceOrderCreated`, `OperationDispatched`, `MaterialMoved`, `MaintenanceCompleted`, `PurchaseRequested`, `SupplierDocumentExpired`, `TrainingExpired`, `QhseIncidentReported`, `CorrectiveActionOverdue`, `IndicatorOutOfTarget`, `DocumentApproved`, `PqrReceived`, `InvoiceReadyForProcessing`.

## 7. Reglas de dependencia
- Módulos de dominio no importan directamente SDKs de proveedores.
- Integraciones no contienen reglas de negocio.
- IA no accede directamente a repositorios ni base de datos.
- UI no ejecuta lógica crítica ni controla permisos.
- Los eventos no deben ser el único registro: PostgreSQL conserva estado transaccional.
