# Operación corporativa de StatsFirmCo

## Organigrama y responsabilidades

```mermaid
flowchart TD
  G["StatsFirmCo · Dirección"] --> D["DagroBI"]
  G --> S["StatsolBI"]
  D --> DC["Comercial y Administración DagroBI"]
  S --> SC["Comercial y Administración StatsolBI"]
  SC --> PA["Administración del portal compartido"]
  S --> T["Gerencia Técnica compartida"]
  T --> O["Operador técnico"]
  O --> P["Gobernanza de productos y calidad"]
  M["Mercadeo transversal"] --> DC
  M --> SC
  M --> T
  DC -->|"Orden de servicio"| T
  SC -->|"Orden de servicio"| T
  P -->|"Resolución técnica"| DC
  P -->|"Resolución técnica"| SC
```

La Dirección aprueba presupuesto y decisiones excepcionales. Comercial conserva
la relación con el cliente, registra la remisión y confirma el cierre de soporte.
Mercadeo entrega identidad y ficha estética. Gerencia Técnica planifica,
asigna y controla entregables. El operador mantiene el inventario de productos,
incluida Pancha, y verifica calidad del soporte. StatsolBI presta gerencia técnica
a DagroBI cuando se contrata. DagroBI puede ofrecer consultoría empresarial.

Las dos incorporaciones iniciales son Comercial/Mercadeo y Operación Técnica.
Dirección asigna las funciones de gerencia y revisión a responsables existentes.
DagroBI puede ampliar su equipo administrativo según su flujo de caja aprobado.
Los agentes existentes apoyan las tareas y no sustituyen a los responsables.

## Categorías y control

| Categoría | Documentación | Custodio funcional |
| --- | --- | --- |
| RRHH & Intern Hub | Contratos, funciones, evaluaciones, actas y trazabilidad | HR-FIN |
| Área Técnica | Charter, SLA, requisitos, calidad, sprints y soporte | Gerencia Técnica |
| Área Financiera | Facturas, P&G, servicios, mantenimiento y compromisos | HR-FIN |
| Cliente | Reuniones, procesos, tratamiento de datos, desarrollo y aceptación | Comercial |

Cada expediente identifica cliente, Terceros, unidad, contrato, referencia CRM,
servicio y canal compartido cuando exista. El registro de revisión documental
documenta una decisión humana. No equivale a una firma electrónica.

## Ciclo de cliente

1. Comercial registra cliente y oportunidad.
2. Mercadeo entrega ficha estética y remisión.
3. Comercial formaliza contrato y orden de servicio.
4. Gerencia Técnica prepara Charter, requisitos y plan.
5. El operador registra planificación y control de cada sprint.
6. Gerencia revisa pruebas y calidad antes de la entrega.
7. Comercial registra la aceptación y transfiere a operación.
8. En soporte, Ingeniería registra la resolución y Comercial confirma con el cliente.

Los proyectos de software usan DevOps y los de datos DataOps. Los servicios
empresariales requieren entregables acordes con su alcance.

## Cobros y documentos

El Charter contiene alcance y gobierno. Las condiciones económicas se documentan
en contrato por servicio y SLA, vinculados a Terceros. Las órdenes por hitos
son 25% al 25% de avance, 25% al 50% y 50% tras aceptación final. Finanzas valida
la emisión y los impuestos conforme a las obligaciones del emisor. Una orden
registrada no constituye una factura electrónica.

## Marca y revisión

La identidad del portal es azul StatsFirmCo. Los documentos usan los logos de
las unidades contratadas y Montserrat. Los datos jurídicos del emisor y los
firmantes deben verificarse antes de la emisión. Los borradores requieren
revisión jurídica y contable cuando corresponda.

La matriz normativa contempla ISO 9001, ISO 9004:2018, ISO 14001,
ISO/IEC 27001, Ley 1581 de 2012 y Ley 527 de 1999 según aplicabilidad.
La referencia a una norma no acredita certificación. HR-FIN revisa las
obligaciones DIAN y la aplicabilidad del RNBD con el asesor correspondiente.

| Referencia | Evidencia documental a revisar | Responsable |
| --- | --- | --- |
| ISO 9001 / [ISO 9004:2018](https://www.iso.org/standard/70397.html) | Objetivos, calidad y mejora | Dirección y Gerencia Técnica |
| [ISO 14001](https://www.iso.org/insights/iso-14001-explained) | Aspectos ambientales aplicables y seguimiento | Dirección |
| [ISO/IEC 27001](https://www.iso.org/standard/27001) | Documentación del sistema de gestión aplicable | Responsable designado |
| [SWEBOK](https://standards.ieee.org/ieee/19759/12607/) | Requisitos, diseño, pruebas y mantenimiento | Gerencia Técnica |
| [Ley 1581 de 2012](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981) | Política, autorizaciones aplicables y acuerdos de tratamiento | HR-FIN |
| [Ley 527 de 1999](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=4276) | Evidencia de aceptación y firma | Legal |
| [DIAN](https://factura-electronica.dian.gov.co/requisitos-para-expedir-4.html) | Facturación aplicable al emisor | Finanzas |

ISO 9004:2000 fue reemplazada por ediciones posteriores. La referencia
«ISO 9004:2001» requiere confirmar la edición con el responsable.

## Integraciones y operación

El espacio corporativo del portal registra expedientes, anexos, revisiones,
fases, solicitudes y órdenes. La referencia CRM vincula el registro existente
de GitHub. Slack Connect requiere un canal compartido previamente habilitado
y la configuración del bot para enviar mensajes. La conversación técnica interna
permanece separada del canal del cliente.

Los registros locales se guardan en `.corporate-data/operations.sqlite`.
En producción se debe configurar `HUB_CORPORATE_DB` en almacenamiento persistente
fuera de los directorios publicados. Cloud Run requiere almacenamiento duradero
compartido para operación con varias instancias. La suite contable sigue siendo
responsable de la factura y de nómina.

## Uso local

1. Iniciar el BFF con `python -m uvicorn portal.bff.main:app --host 127.0.0.1 --port 8095`.
2. Abrir `http://127.0.0.1:8095/admin/` y entrar en **Expedientes y operación corporativa**.
3. Crear el expediente desde CRM o desde el formulario. Completar Terceros,
   unidad, emisor, firmantes y canales correspondientes.
4. Generar borradores con los campos del catálogo. Descargar, completar y
   adjuntar la versión revisada cuando corresponda. Registrar la revisión humana.
5. Avanzar las fases cuando estén aprobados los documentos requeridos.
   En software y datos, registrar planificación y control por número de sprint.
6. Remitir a Jira desde el expediente y comunicar la orden al canal interno
   de Ingeniería. Los mensajes al cliente se envían al canal compartido.
7. Registrar órdenes por hito y vincular la referencia de la factura que
   Finanzas haya emitido en la suite contable.

## Integraciones y límites

- Slack utiliza `CORPORATE_SLACK_BOT_TOKEN` en el servidor. El canal Slack
  Connect se habilita previamente en Slack y se registra por su identificador.
- La remisión Jira utiliza la configuración existente del BFF. El registro
  conserva la referencia devuelta por Jira.
- PDF requiere LibreOffice y Montserrat instalados en el entorno de ejecución.
  El contenedor incluye ambos. La exportación local requiere la misma disponibilidad.
- El almacenamiento SQLite está pensado para operación local de una instancia.
  Para producción con varias instancias se necesita migrar el almacén a una base
  compartida duradera antes de habilitar el servicio. El despliegue actual de
  Cloud Run no proporciona esa persistencia.
- Las órdenes no emiten facturas automáticamente. La emisión y conciliación
  fiscal corresponden a la suite contable y a Finanzas.
- Las plantillas son borradores sujetos a revisión jurídica y contable.
  Los originales históricos permanecen sin cambios.

## Verificación

Ejecutar `python -m unittest discover -s tests -v` y
`python scripts/audit_corporate_documents.py`. El informe registrado está en
[Inspección documental](inspeccion-documental.md). La revisión visual final
de Word y PDF y las pruebas con servicios reales se realizan antes de producción.
