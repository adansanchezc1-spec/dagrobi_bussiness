# Documento 04. Gobierno de datos e integraciones
**Versión 1.0 · Propuesta**

## 1. Objetivo
Establecer cómo se crean, mantienen, sincronizan, clasifican, protegen y consumen los datos de Advanced Gear para que la centralización no produzca duplicidad ni contradicciones.

## 2. Principios
1. Una entidad, un sistema de registro designado.
2. La plataforma central no se convierte automáticamente en dueña de datos existentes.
3. Los datos integrados conservan ID de origen y trazabilidad.
4. La sincronización debe ser observable, idempotente y reconciliable.
5. La calidad se mide y tiene dueño de negocio.
6. Los permisos acompañan al dato y al documento.
7. Los datos personales se tratan para finalidades definidas y con base jurídica adecuada.

## 3. Gobierno y responsabilidades
- **Data Owner:** líder del área que responde por definición, uso y calidad.
- **Data Steward:** mantiene catálogos, reglas, calidad y resolución de duplicados.
- **Data Custodian:** TI administra almacenamiento, seguridad, respaldo y disponibilidad.
- **Integration Owner:** responsable técnico/funcional de cada conector.
- **Privacy/Security Owner:** revisa clasificación, finalidad, acceso y retención.

## 4. Catálogo inicial de dominios
| Dominio | Data owner sugerido | Fuente candidata | Datos críticos |
|---|---|---|---|
| Clientes/contactos | Comercial | Odoo | NIT/identificación, razón social, contactos, consentimiento |
| Oportunidades/ventas | Comercial | Odoo | etapa, valor, propuesta, responsable |
| Proveedores | Compras | Odoo o módulo aprobado | identificación, documentos, evaluación |
| Colaboradores | Talento Humano | Buk | datos personales, cargo, estado |
| Activos/inventario | Operaciones/Activos | Odoo | código, estado, ubicación, mantenimiento |
| Servicios/órdenes | Operaciones | Plataforma/Odoo según decisión | alcance, asignación, ejecución |
| Documentos SGI | QHSE/propietario | SharePoint candidato | código, versión, aprobación, vigencia |
| Finanzas | Finanzas | Odoo | pagos, cuentas, facturas, soportes |
| Indicadores | Dueño del proceso/QHSE | Plataforma central | fórmula, meta, medición, evidencia |

## 5. Modelo de sincronización
- **Lectura inicial:** extraer metadatos, campos y volúmenes sin modificar fuentes.
- **Mapeo:** equivalencias entre campos y catálogos.
- **Carga inicial:** staging, validación, reporte de errores y aprobación.
- **Incremental:** webhook/evento cuando exista; polling controlado si no.
- **Reconciliación:** conteos, hashes o reglas de comparación.
- **Conflictos:** regla por entidad/campo: fuente maestra, última modificación o resolución humana; no usar “último gana” de forma indiscriminada.
- **Observabilidad:** estado por conector, latencia, errores, reintentos, backlog y última sincronización exitosa.

## 6. Contrato de integración mínimo
Cada conector define: propietario, propósito, entidades, dirección (R/O/B), scopes, autenticación, límites, frecuencia, webhooks, idempotencia, paginación, tratamiento de errores, retención, datos sensibles, pruebas y plan de revocación.

## 7. Calidad de datos
Dimensiones: completitud, validez, unicidad, consistencia, oportunidad y exactitud. Reglas iniciales: identificación normalizada; correo/teléfono con formato; catálogo de estados; campos obligatorios por etapa; vigencia documental; referencia válida a cliente/orden/activo; fecha de actualización.

## 8. Clasificación
- **Pública:** contenido publicado, portafolio y datos autorizados.
- **Uso interno:** organigrama, procedimientos, formatos, inventarios e indicadores internos.
- **Confidencial:** datos personales, salud/biométricos, nómina, banca/finanzas, precios, propuestas, contratos, información de pozos/operaciones de clientes y secretos.
La clasificación y ejemplos deben ratificarse con ADM-PO-03 y el responsable de privacidad.

## 9. Retención y ciclo de vida
Definir por categoría: finalidad, base de tratamiento, responsable, plazo, archivo, bloqueo, eliminación, conservación legal y atención de derechos. No fijar plazos sin validación jurídica/documental.

## 10. Indicadores de gobierno
Porcentaje de entidades con owner, calidad por dominio, duplicados, sincronizaciones exitosas, latencia, incidencias abiertas, datos sin clasificación, accesos excepcionales y documentos vencidos.
