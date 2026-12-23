# mi_proyecto

Plantilla modular de **Ciencia de Datos e Ingeniería de Software** construida bajo principios **SOLID**, **PEP 8**, reproducibilidad con **scikit-learn `Pipeline`**, seguimiento de experimentos con **MLflow** y visualización unificada (**Matplotlib**, **Seaborn**, **Plotly** y **Streamlit**).

## Reglas de arquitectura

1. **La lógica vive en `src/mi_proyecto/`**: los *notebooks* (`notebooks/`) y la aplicación Streamlit (`app/`) solo importan funciones del paquete sin duplicar código.
2. **Preprocesamiento dentro de `sklearn.pipeline.Pipeline`**: todas las transformaciones se ajustan exclusivamente sobre entrenamiento y se serializan junto al modelo para evitar fuga de datos (*data leakage*).
3. **URI de MLflow centralizada**: entrenamiento, inferencia y vistas de Streamlit comparten la misma URI (`sqlite:///mlflow.db` por defecto en `configs/config.yaml`).
4. **Control de versiones limpio**: `data/`, `models/`, `mlruns/`, `mlartifacts/`, `mlflow.db`, `.env` y `.venv/` permanecen ignorados en Git.

## Inicio rápido

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate

pip install -e ".[dev]"
pytest
streamlit run app/streamlit_app.py
```

## Flujo de trabajo (`Makefile`)

- `make data`: ejecuta carga, limpieza, validación y construcción de *features*.
- `make train`: entrena el `Pipeline`, evalúa métricas y registra el experimento en MLflow.
- `make app`: inicia la interfaz Streamlit en `app/streamlit_app.py`.
- `make test`: ejecuta `ruff` y `pytest`.
