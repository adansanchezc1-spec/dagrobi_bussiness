# Código Fuente de Producción — `DagroBI v3.2` (`src/`)

**Plataforma**: DagroBI · Plataforma B2B de Inteligencia Agroempresarial  
**Fase PDCO**: `OPERATIONS` | **Active Skill**: `05-maintenance`  
**Estándares**: SWEBOK, DAMA-DMBOK 2, Clean Architecture, SOLID, PEP 8.

---

## Módulos Activos del Sistema

| Paquete | Responsabilidad |
| :--- | :--- |
| `src/api/` | API REST FastAPI (autenticación JWT + `PBKDF2`, dashboards `D1–D8` + OLAP, Agente DataMaster-AI, CRM comercial, finanzas admin, healthchecks y caché compartido `L1 + Redis L2` en `cache.py`). |
| `src/dataops/` | Capa de acceso a datos analíticos y transaccionales: conector Databricks SQL (`agro_lakehouse.gold_star`), repositorio de vistas `D1–D8`, pronósticos ML (`scikit-learn` en `analytics/forecasting.py`) y pool SQLAlchemy PostgreSQL 16. |
| `src/chatbot_agent/` | Motor cognitivo ReAct de DataMaster-AI: inferencia estadística bifurcada, optimización lineal Simplex HiGHS y consultas en lenguaje natural sobre Databricks SQL. |
| `src/finance/` | Contabilidad por partida doble (PUC Colombia), motor tributario e informes financieros administrativos sobre PostgreSQL 16. |
| `src/solutions/` | Fábrica de recetas reutilizables por cliente y catálogo tipado de stacks por rol; FastAPI permite consultar perfiles, filtrar recetas compatibles y recomendarlas sin acoplar los módulos de negocio. |

> **Nota arquitectónica**: La ingesta y curaduría de datos desde fuentes primarias (DANE, SIPSA, IDEAM, ICA) se ejecuta exclusivamente en el pipeline de **Databricks Lakehouse**, fuera de este repositorio web/API.
