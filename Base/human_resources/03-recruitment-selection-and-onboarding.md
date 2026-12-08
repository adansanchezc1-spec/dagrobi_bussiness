# Manual de Reclutamiento, Selección Técnica Basada en Evidencia y Onboarding / Offboarding Seguro · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Estándares de Referencia**: ISO 9001:2015 (Cláusula 7.2) · ISO/IEC 27001:2022 (Controles 6.1 a 6.5 Seguridad en Recursos Humanos) · Código Sustantivo del Trabajo (Colombia)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  
**Fecha**: `2026-11-30`  

---

## 1. Flujo Estandarizado de Reclutamiento y Selección Basada en Evidencia

En DagroBI no seleccionamos talento únicamente por hoja de vida: todo candidato a cualquiera de las **6 funciones operativas (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`)** debe superar una **Prueba Práctica sobre el Dominio Real del Agro Colombiano** y una **Validación Ética sobre la Política de Cero Datos Ficticios**.

```mermaid
flowchart LR
    S1["ETAPA 1<br/>Requisición y Perfil<br/>(Líder + HR-FIN)<br/>Verifica MOF"] --> S2["ETAPA 2<br/>Filtro Curricular y<br/>Screening ISO 27001<br/>(Títulos y Referencias)"]
    S2 --> S3["ETAPA 3<br/>Prueba Técnica Práctica<br/>DagroBI (48h / En Vivo)<br/>Según Rol DA..BI"]
    S3 --> S4["ETAPA 4<br/>Defensa Técnica con<br/>Par Revisor (QG-3) y<br/>Chief Data Steward (DS)"]
    S4 --> S5["ETAPA 5<br/>Entrevista Cultural y<br/>Ética Científica con<br/>Dirección General (DIR)"]
    S5 --> S6["ETAPA 6<br/>Oferta, Firma de NDA,<br/>Contrato CST/B2B y<br/>Onboarding 30-60-90"]
```

---

## 2. Banco Oficial de Pruebas Técnicas por Función (`Retos Reales DagroBI`)

Cada candidato resuelve un caso práctico diseñado a partir de los módulos reales de `AgroStatsApp v3.0.0`:

| Rol Evaluado | Nombre del Reto Técnico | Descripción de la Prueba Práctica | Criterio de Aprobación Obligatorio (`Pass / Fail`) |
|:---:|---|---|---|
| **`DO`** *(DataOps)* | **Reto Medallion & Resiliencia sin Datos Ficticios** | Construir en Python 3.11+ un conector de ingesta que calcule el checksum `SHA-256` en capa Bronze, valide un esquema con SQLAlchemy/Pydantic y simule una caída de la fuente externa. | **Aprueba si**: Registra el fallo en bitácora, conserva la última carga válida y **no** genera datos aleatorios de relleno; cumple PEP 8 y `pytest`. |
| **`DS`** *(Data Steward)* | **Reto Forense Rubin 1976 & DIVIPOLA** | Recibe un dataset de precios agrícolas con códigos municipales corruptos, duplicados y 18% de valores nulos. Debe diagnosticar el mecanismo de faltantes (`MCAR/MAR/MNAR`) y proponer el contrato de curaduría. | **Aprueba si**: Homologa contra los 1.104 códigos DIVIPOLA oficiales, verifica que la imputación mantenga $|\Delta\sigma/\sigma| < 0.10$ y etiqueta `_is_imputed = true`. |
| **`CI`** *(Data Science)* | **Reto Estadística Dual (`SciPy`) + Simplex (`HiGHS`)** | 1) Comparar precios entre 3 centrales mayoristas eligiendo justificación paramétrica vs. no paramétrica. 2) Formular en `scipy.optimize.linprog` (`HiGHS`) la compra óptima de 50 toneladas entre 4 plazas. | **Aprueba si**: Ejecuta primero Shapiro-Wilk y Levene antes de elegir Kruskal-Wallis, y encuentra la solución óptima global Simplex sin errores de restricción. |
| **`BI`** *(Analítica / IHC)* | **Reto Plotly OKLCH & WCAG 2.2 AA** | Diseñar un tablero en HTML/CSS/Plotly.js para el flujo de abastecimiento mayorista usando los tokens de `design_tokens.css` y la paleta Okabe-Ito. | **Aprueba si**: Incluye fuente, período, unidad, contraste WCAG 2.2 AA y maneja explícitamente los estados `loading`, `ready`, `empty`, `stale` y `error`. |
| **`PF`** *(Procesos / FinOps)* | **Reto BPMN 2.0.2 & Línea Base FinOps** | Modelar el flujo `AS-IS` y `TO-BE` de compras de una planta agroindustrial en BPMN 2.0 con matriz RACI, y auditar una tabla de facturas de insumos frente a la mediana regional. | **Aprueba si**: El XML BPMN 2.0 es sintácticamente válido y cuantifica el sobrecosto solo sobre facturas verificadas sin extrapolar ahorros sin respaldo. |
| **`DA`** *(Account Owner)* | **Reto Demo Ejecutiva de 15 Minutos y Cotización Multi-Servicio** | Conducir un *role-play* de Demo de 15 minutos con un gerente de agroindustria y estructurar una propuesta combinando 3 servicios (`S4 + S3 + S2`) aplicando la matriz de [`prices/`](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/prices). | **Aprueba si**: Aplica correctamente el descuento del `-20%` para 3 servicios, respeta las fronteras del producto (no promete gestión de fincas) y exige `QG-1`. |

---

## 3. Controles de Seguridad en la Contratación (`ISO/IEC 27001:2022` — Cláusulas 6.1 y 6.2)

Antes de otorgar acceso a cualquier repositorio, servidor o base de datos de clientes, `HR-FIN` verifica y archiva:

1. **Verificación de Antecedentes y Credenciales (*Control 6.1 — Screening*)**:
   - Validación de títulos académicos, tarjeta profesional (cuando aplique), referencias laborales de los últimos 2 empleos y certificados de antecedentes legales vigentes en Colombia.
2. **Firma Obligatoria del Acuerdo de Confidencialidad y No Divulgación (`NDA` — *Control 6.6*)**:
   - Protege el código fuente de `AgroStatsApp v3.0.0`, las credenciales de `agro_lakehouse.gold_star`, las metodologías de `DataMaster-AI` y, especialmente, los **datos privados suministrados por las empresas clientes** bajo la Ley 1581 de 2012.
3. **Cláusula de Propiedad Intelectual y Ética Científica**:
   - Cesión patrimonial de desarrollos, scripts, modelos y diagramas BPMN producidos durante el contrato a favor de **StatsFirm Colombia (`NIT 901.452.880-1`)**, y adhesión firmada a la **Política de Cero Datos Ficticios**.
4. **Afiliación Integral a Seguridad Social (Colombia)**:
   - Afiliación previa al primer día laboral a **ARL (Riesgo I para trabajo remoto/oficina o Riesgo II/III para visitas a plantas/centrales mayoristas)**, **EPS**, **Fondo de Pensiones (AFP)** y **Caja de Compensación Familiar**.

---

## 4. Plan Estructurado de Onboarding 30-60-90 Días

Todo nuevo integrante de DagroBI sigue este programa de inmersión técnica y cultural:

### 📅 Fase 1: Días 1 a 7 (Inmersión Técnica y Normativa)
- [ ] **Día 1 (Bienvenida y Cultura)**: Revisión del [**Manual Corporativo (`corporate-manual.md`)**](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/docs/00-corporate/corporate-manual.md), organigrama de las 6 funciones, matriz RACI, las 5 Puertas de Calidad (`QG-1..QG-5`) e inducción en **SG-SST**.
- [ ] **Día 2 (Despliegue Local de `AgroStatsApp v3.0.0`)**: Clonar el repositorio, configurar `.env` con credenciales de desarrollo, levantar `docker compose --env-file .env -f infra/docker-compose.yml up --build --wait`, registrar una empresa de prueba en `http://localhost:8080/register`, confirmar el token en `http://localhost:8025` y verificar `/api/v1/health/ready`.
- [ ] **Días 3 y 4 (Inmersión en el Lakehouse `agro_lakehouse.gold_star`)**: Recorrido guiado por el `Chief Data Steward (DS)` sobre las 12 tablas y vistas certificadas (`2.842.625` registros), la taxonomía de Rubin (1976) y el catálogo DIVIPOLA de los 1.104 municipios.
- [ ] **Días 5 a 7 (Inmersión en Productos `P1–P12`, Servicios `S1–S5` y Tarifario `prices/`)**: Estudio profundo de la suite `D1–D8`, el motor `StatsEnginePython` (`SciPy` + Simplex `HiGHS`), `forecasting.py` y el modelo operativo por encargo.

### 📅 Fase 2: Días 8 a 30 (Ejecución Asistida y Primera Puerta `QG-3`)
- [ ] Participar como co-ejecutor en su primer Sprint Express (`S1` a `S5`) o *Pull Request* de plataforma bajo la mentoría de un líder senior.
- [ ] Aprobar su primera revisión técnica independiente (`QG-3`) sin hallazgos críticos.
- [ ] Si pertenece a `DA`, `PF` o `BI`, conducir su primera Demo de 15 minutos ante el equipo interno.

### 📅 Fase 3: Días 31 a 60 (Autonomía Operativa)
- [ ] Asumir la responsabilidad (`R` en la matriz RACI) de su primer entregable completo de cliente o módulo de producto.
- [ ] Actuar por primera vez como **Par Revisor Independiente (`QG-3`)** del trabajo de otro compañero, aplicando la lista de chequeo SOLID / PEP 8 / DAMA-DMBOK 2.

### 📅 Fase 4: Días 61 a 90 (Consolidación y Evaluación de Período de Prueba)
- [ ] Lograr una tasa de aprobación a la primera (*First-Time-Right* en `QG-5`) del 100% en sus entregas del mes.
- [ ] Evaluación formal de cierre de período de prueba (60 días según CST) con su líder y Dirección General.

---

## 5. Protocolo de Offboarding y Revocación Segura de Accesos (`ISO/IEC 27001` — Control 6.5)

Cuando finaliza la vinculación de un colaborador o consultor, `HR-FIN` y `DO` ejecutan en **menos de 2 horas** la siguiente lista de bloqueo y cierre:

1. **Revocación Inmediata de Credenciales Tecnológicas (`DO`)**:
   - Rotación o revocación de accesos a **Databricks Unity Catalog (`DATABRICKS_TOKEN`)**, bases de datos **PostgreSQL**, repositorios **Git**, servidores VPS/Cloud, cuentas de correo y Meta Business Suite / WhatsApp Business.
2. **Devolución y Borrado Certificado de Datos de Clientes (`DS` + `DO`)**:
   - Verificación de que ningún dataset de clientes (`S1–S5`) ni archivo `.env` permanezca en equipos locales personales; firma del **Acta de Destrucción/Devolución de Información Confidencial**.
3. **Transferencia de Conocimiento (*Handover*)**:
   - Entrega documentada de los encargos activos, ramas de código comiteadas y actas de estado al nuevo responsable asignado por `DIR`.
4. **Liquidación Definitiva y Paz y Salvo (`HR-FIN`)**:
   - Pago de liquidación de prestaciones sociales conforme al Código Sustantivo del Trabajo, examen médico ocupacional de egreso y emisión del certificado laboral.
