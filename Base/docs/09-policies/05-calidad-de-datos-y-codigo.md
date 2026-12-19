# POL-05 — Política de Calidad de Datos, Ingeniería de Software y Despliegues

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `DS` (Datos), `DO` (Plataforma/CI-CD) y `CI` (Ciencia de Datos)  
**Estándares:** SWEBOK v4 · DAMA-DMBOK 2 · ISO/IEC 25010 · ISO/IEC 25012 · SOLID · PEP 8  

---

## 1. Reglas de Calidad de Datos (Cero Datos Ficticios)
- **NO DEBE** incluirse ningún dato inventado, sintético o no verificado en reportes, tableros BI o modelos entregados a clientes de **DagroBI** o **StatsFirmCo**.
- Todo dataset de producción **DEBE** documentar su fuente oficial (SIPSA, EVA, ICA, IDEAM, ERP del cliente), fecha de corte, cobertura y tratamiento de nulos.
- Todo análisis cuantitativo o modelo de Machine Learning **DEBE** incluir métricas de validación verificables (RMSE/MAPE, intervalos de confianza o pruebas de hipótesis).

## 2. Reglas de Ingeniería de Software (S6 y Plataforma Interna)
- Todo código Python **DEBE** cumplir **PEP 8** y todo proyecto de software **DEBE** respetar principios **SOLID**, separación de capas y documentación de arquitectura antes de codificar (marco PDCO).
- Toda funcionalidad nueva o corrección **DEBE** incluir pruebas automatizadas (`pytest` o `node --test`) y pasar el Quality Gate de CI/CD antes de integrarse a `main`.
- **NO DEBE** hacerse `push` directo de cambios no probados a producción sin trazabilidad en un ticket de Jira (`CRM-XX`) o Pull Request revisado.
- Todo despliegue a Cloud Run o Cloudflare Pages **DEBE** verificarse tras publicar (HTTP 200 y smoke test funcional).
