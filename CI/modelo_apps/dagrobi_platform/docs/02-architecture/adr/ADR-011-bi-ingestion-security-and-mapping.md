# ADR-011: Ingesta Segura (CSV/XLSX/SQL Solo Lectura), Perfilado DAMA y Agente de Mapeo

- **Fecha**: 2026-12-11
- **Estado**: Aceptado
- **Fase PDCO**: `PLAN → DEVELOPMENT`
- **Estándares**: DAMA-DMBOK 2, OWASP File Upload & Injection Prevention, Ley 1581 de 2012 (Colombia), SOLID

---

## 1. Contexto

En la Fase 2 del módulo «BI Empresarial», cada empresa cliente aporta archivos CSV/XLSX o credenciales de lectura hacia su base de datos en Finanzas, Contabilidad y Talento Humano. Todos los insumos aportados por clientes (bytes del archivo, hojas Excel, nombres de columnas y valores de celda) deben tratarse como **entrada no confiable** (Regla 5) y los datos personales de RRHH deben minimizarse y protegerse (Regla 6).

## 2. Decisión

1. **Conectores CSV/XLSX con defensa en profundidad (`src/bi_empresarial/ingestion/`)**:
   - Límite duro de tamaño por archivo (`10 MB` por defecto, tope máximo `25 MB`), filas (`100,000`), columnas (`120`) y longitud de celda (`500` caracteres).
   - **XLSX seguro**: antes de abrir con `openpyxl(..., read_only=True, data_only=True)`, se inspecciona el contenedor ZIP para rechazar macros (`vbaProject.bin`, extensiones `.xlsm`/`.xlsb`), exceso de hojas (`> 15`) y *zip-bombs* (tamaño XML descomprimido o relación de compresión anómala).
   - **Cero ejecución de fórmulas**: las celdas que inician con `=`, `+`, `-` (cuando no son número válido), `@`, `\t` o `\r` se detectan, registran en el reporte de calidad y se neutralizan en lectura/exportación.
   - **Plantillas descargables**: generación determinista por dominio (`finanzas`, `contabilidad`, `talento_humano`) en CSV y XLSX sin datos ficticios de producción.

2. **Conector SQL de solo lectura (`ReadOnlySqlConnector`)**:
   - Dialecto restringido (`postgresql`, `mysql`), validación previa de identificadores y consultas `SELECT` (`validate_safe_readonly_sql`), transacción explícita `READ ONLY`, `statement_timeout` (5 s) y `LIMIT` acotado.
   - Las cadenas de conexión (DSN) se cifran con `Fernet` (`ADR-012`), nunca se retornan por API ni aparecen en bitácoras.

3. **Perfilado, validación contable y reporte DAMA (`DataProfiler` + `QualityValidator`)**:
   - Evalúa completitud, validez de tipos, duplicados, rangos numéricos y coherencia temporal (p. ej. `fecha_retiro >= fecha_ingreso`).
   - Para `contabilidad`, verifica de forma determinista (`Decimal`, reutilizando `src/finance/ledger_rules`) la **partida doble** (`SUM(debito_cop) == SUM(credito_cop) > 0`) y, cuando hay saldos clasificados, la **ecuación patrimonial** (`Activo == Pasivo + Patrimonio`). Un descuadre o error crítico bloquea el conjunto (`status = "blocked"`).
   - Todo reporte incluye la nota explícita de que es gestión analítica y no asesoría contable, legal ni tributaria (Regla 7).

4. **Agente de mapeo híbrido con confirmación humana (`ColumnMappingAgent`)**:
   - Motor determinista de normalización + sinónimos por dominio + compatibilidad de tipo/rango que entrega `confidence ∈ [0, 1]` y justificación explicita.
   - Refinamiento opcional vía `LLMProviderPort`: envía **únicamente nombres de columna sanitizados contra prompt-injection y tipo inferido**; **nunca** envía filas ni valores PII (Regla 5 y Regla 6).
   - Todo mapeo con `confidence < 0.75` o marca `pii_flag = True` exige confirmación humana antes de persistir registros canónicos.
   - Los identificadores de empleados (`empleado_id`, etc.) se seudonimizan con HMAC-SHA256 por `tenant_id` antes de almacenarse.

## 3. Consecuencias

- **Positivas**: Cero ejecución de macros o fórmulas; resistencia verificable frente a *zip-bombs* y *prompt injection*; trazabilidad por versión en `bi.mapping_specs` y `bi.quality_reports`; operación completa a costo `$0` sin requerir LLM.
- **Negativas / Trade-offs**: Archivos superiores a 25 MB o 100k filas requerirán en fases futuras ingesta por lotes/streaming; el conector SQL requiere el driver correspondiente (`psycopg` / `pymysql`) en tiempo de ejecución.
