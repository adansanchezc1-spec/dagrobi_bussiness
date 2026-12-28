# Criterios de Aceptación y Matriz de Trazabilidad — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN` · **Skill Activa:** `01-requirements` |

---

## 1. Criterios para Considerar la Primera Versión Productiva Terminada

La primera versión productiva (Release 1.0) solo se considera completa si cumple **todos** los criterios siguientes:

1. **Seguridad e Identidad:** Los usuarios se autentican de forma centralizada (MFA en perfiles privilegiados) y solo acceden a datos y acciones autorizadas por RBAC/ABAC.
2. **Centralización Controlada:** Existe una fuente central de datos operativos en PostgreSQL con matriz de autoridad aprobada y sin duplicidad descontrolada.
3. **Integraciones Monitoreadas:** Las integraciones críticas operan de forma idempotente (eventos duplicados no crean transacciones duplicadas) y tienen panel de salud y alertas.
4. **Procesos Validados:** Los procesos prioritarios cuentan con modelos BPMN 2.0 validados por los dueños de proceso y pruebas de caminos felices, rechazo y timeout.
5. **Automatizaciones Trazables:** Todas las automatizaciones registran evidencia de ejecución, manejo de errores y escalamientos.
6. **Pruebas de Aceptación (UAT):** Los módulos críticos cuentan con casos UAT aprobados y firmados por los dueños de proceso.
7. **Indicadores Auditables:** Los dashboards muestran fórmula, fuente oficial, periodo y fecha de última actualización.
8. **IA Segura (Pública e Interna):**
   - El chatbot público **nunca** accede ni filtra información interna.
   - El asistente interno aplica filtros ACL antes de recuperar contenido RAG.
   - Las acciones sensibles requieren confirmación explícita y las críticas mantienen aprobación humana formal.
9. **Continuidad Probada:** Se ha ejecutado y documentado un ensayo exitoso de respaldo y restauración de base de datos.
10. **Documentación y Capacitación:** Existe documentación técnica/funcional actualizada y los responsables por área han recibido capacitación.

---

## 2. Definition of Ready (DoR) y Definition of Done (DoD)

### Definition of Ready (Antes de iniciar un Sprint)
- [ ] Historia de usuario vinculada a requerimiento (`DAT/COM/...`), caso de uso (`UC-XXX`) y proceso BPMN (`P01..P10`).
- [ ] Reglas de negocio, campos obligatorios y formato oficial vigente validados.
- [ ] Permisos por rol y clasificación de datos definidos.
- [ ] Criterios de aceptación verificables redactados.
- [ ] Dependencias técnicas o de APIs externas resueltas o acotadas con mock aprobado.

### Definition of Done (Para cerrar una Historia / Sprint)
- [ ] Código revisado (PR aprobado) siguiendo Clean Code / Google Java Style / estándares TypeScript.
- [ ] Pruebas unitarias (≥ 80% en lógica crítica) e integración en verde en pipeline CI/CD.
- [ ] Validación de permisos por rol, clasificación y sin secretos expuestos.
- [ ] Migraciones Flyway probadas y contratos OpenAPI actualizados.
- [ ] Telemetría, logs estructurados y auditoría verificados.
- [ ] Desplegado en `Staging` y aceptado por Product Owner / dueño de proceso.

---

## 3. Matriz Maestra de Trazabilidad

| Objetivo | Módulo | Requerimientos | Casos de Uso | Proceso BPMN | Entidades Clave | Sprint Objetivo |
|---|---|---|---|---|---|---|
| `OBJ-01, OBJ-06, OBJ-08` | T01 Datos / Núcleo | `DAT-001..020`, `RNF-004` | `UC-001`, `UC-002`, `UC-027`, `UC-028` | Transversal | `Usuario`, `Rol`, `SistemaExterno`, `Sincronizacion` | Sprints 1–3 |
| `OBJ-02, OBJ-03, OBJ-04` | T03 BPM / Notif. | `RNF-003`, `RNF-007` | `UC-026`, `UC-028` | `P01`–`P10` | `Proceso`, `InstanciaProceso`, `Tarea`, `Aprobacion` | Sprints 2–3 |
| `OBJ-02, OBJ-03, OBJ-07` | M01 Comercial | `COM-001..016`, `IA-001` | `UC-003..007`, `UC-023` | `P01_Gestion_Comercial` | `Cliente`, `Lead`, `Oportunidad`, `Propuesta` | Sprint 4 |
| `OBJ-02, OBJ-04` | M02 Operaciones | `OPE-001..016` | `UC-008..011` | `P02_Gestion_Operativa` | `OrdenServicio`, `RecursoAsignado`, `EquipoActivo` | Sprint 5 |
| `OBJ-02, OBJ-03, OBJ-04` | M03 Compras | `COMPR-001..014` | `UC-012..014` | `P03_Compras_Proveedores` | `Proveedor`, `Requisicion`, `Cotizacion`, `OrdenCompra` | Sprint 6 |
| `OBJ-04, OBJ-08` | M04 Talento Humano | `TH-001..010` | `UC-021` | `P04_Talento_Humano` | `Colaborador`, `Formacion`, `DocumentoLaboral` | Sprint 7 |
| `OBJ-02, OBJ-04, OBJ-05` | M05 QHSE / SGI | `QHSE-001..016` | `UC-015`, `UC-016` | `P06_QHSE_Hallazgos` | `Riesgo`, `Hallazgo`, `Incidente`, `AccionCorrectiva` | Sprint 7 |
| `OBJ-01, OBJ-04` | M07 Admin-Finanzas | `ADM-001..010` | `UC-020` | `P07_Administrativo_Financiero` | `Gasto`, `CuentaPorPagar`, `Factura` | Sprint 8 |
| `OBJ-01, OBJ-02, OBJ-08` | M08 Documental | `DOC-001..012` | `UC-017` | `P09_Gestion_Documental` | `Documento`, `VersionDocumento`, `Vencimiento` | Sprint 8 |
| `OBJ-05, OBJ-09` | M06 Indicadores / BI | `BI-001..013` | `UC-018` | `P05_Indicadores_SGI` | `Indicador`, `Meta`, `Medicion` | Sprint 9 |
| `OBJ-04, OBJ-05` | M09 PQR y Satisfacción | `PQR-001..008` | `UC-022` | `P08_PQR_Satisfaccion` | `PQR`, `RespuestaPQR`, `EncuestaSatisfaccion` | Sprint 9 |
| `OBJ-05, OBJ-09` | M10 Gerencial | `GER-001..008` | `UC-019`, `UC-026` | `P10_Gestion_Gerencial` | `Indicador`, `Aprobacion`, `InstanciaProceso` | Sprint 9 |
| `OBJ-07, OBJ-08` | T02 IA Avanzada | `IA-002..015` | `UC-024`, `UC-025` | Transversal | `ConversacionIA`, `MensajeIA`, `ToolInvocation` | Sprints 10–11 |
