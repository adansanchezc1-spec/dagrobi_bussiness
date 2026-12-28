# Diagrama de Clases UML (Dominio Esencial v2.0) — Advanced Gear

**Fase PDCO:** `PLAN → DEVELOPMENT` · **Skill Activa:** `02-architecture` · **Alineado a:** `docs/03-processes/` (17 modelos BPMN)

```mermaid
classDiagram
    class Cliente {
        +UUID id
        +String taxId
        +String legalName
        +String odooId
        +Boolean optOutComercial
        +validarConsentimientoCP_PO_01() Boolean
    }
    class Consentimiento {
        +UUID id
        +String politica
        +String canal
        +DateTime otorgadoEn
        +DateTime revocadoEn
        +estaVigente() Boolean
    }
    class CampanaMasiva {
        +UUID id
        +String canal
        +int enviados
        +int excluidosLey1581
        +filtrarAudienciaCOM_F_02()
    }
    class Oportunidad {
        +UUID id
        +String origenRRSS
        +String etapa
        +Decimal valorEstimado
        +crearPropuesta() Propuesta
        +activarP02() OrdenServicio
    }
    class OrdenServicio {
        +UUID id
        +String codigo
        +Boolean preJobOk
        +Boolean opF15F16Conciliado
        +Boolean postJobOk
        +enviarSoportesAP01()
    }
    class Proveedor {
        +UUID id
        +String taxId
        +String criticidad
        +EstadoProveedor estado
        +bloquearPorIncumplimiento()
    }
    class AuditoriaProveedor {
        +UUID id
        +String codigoFormato
        +Date fechaAuditoria
        +Boolean conforme
        +generarReporteIncumplimiento()
    }
    class OrdenCompra {
        +UUID id
        +String numeroOC
        +Decimal total
        +EstadoAprobacion estado
        +sincronizarOdooSP04()
    }
    class Colaborador {
        +UUID id
        +String identificacion
        +String cargo
        +String sistemaMaestroRRHH
        +auditarExpedienteADM_F_03()
    }
    class IndicadorSGI {
        +UUID id
        +String codigoQHSE_F_71
        +String formulaValidada
        +Decimal metaQHSE_F_21
        +calcularYComparar() Medicion
    }
    class HallazgoQHSE {
        +UUID id
        +String tipoFormato
        +String severidad
        +String leccionAprendidaF15
        +verificarEficacia()
    }
    class RegistroFinanciero {
        +UUID id
        +String tipoFormatoADM
        +Decimal monto
        +String odooDocRef
        +contabilizarOdooSP04()
    }
    class DocumentoControlado {
        +UUID id
        +String codigoQHSE_F_00
        +int version
        +Date vigencia
        +ClasificacionADM_PO_03 clasificacion
        +String sharePointUri
    }
    class TicketPQR {
        +UUID id
        +String tipoFormatoCOM
        +String severidad
        +DateTime slaDueAt
        +derivarAP06()
    }

    Cliente "1" --> "0..*" Consentimiento
    CampanaMasiva "0..*" --> "1..*" Cliente : segmenta COM-F-02
    Cliente "1" --> "0..*" Oportunidad
    Oportunidad "0..1" --> "0..1" OrdenServicio : callActivity P02
    OrdenServicio "1" --> "0..*" RegistroFinanciero : ADM-F-30 / F-32
    Proveedor "1" --> "0..*" AuditoriaProveedor : P03B CP-F-08
    Proveedor "1" --> "0..*" OrdenCompra : P03
    OrdenCompra "1" --> "0..*" RegistroFinanciero : ADM-F-22
    Colaborador "1" --> "0..*" DocumentoControlado : ADM-F-03
    Proveedor "1" --> "0..*" DocumentoControlado : CP-F-07/08
    IndicadorSGI "1" --> "0..*" HallazgoQHSE : desviacion P06
    TicketPQR "0..*" --> "0..1" HallazgoQHSE : COM-F-10 a P06
```
