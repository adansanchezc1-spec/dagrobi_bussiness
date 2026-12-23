"""Punto de entrada y navegación de la aplicación Streamlit."""

from __future__ import annotations

import streamlit as st

from app.views import datos, eda, modelos, prediccion
from mi_proyecto.config import load_config


def main() -> None:
    """Inicializa configuración compartida y enruta entre vistas."""
    st.set_page_config(page_title="mi_proyecto · Ciencia de Datos", layout="wide")
    cfg = load_config()

    st.sidebar.title(cfg.name)
    page = st.sidebar.radio(
        "Navegación",
        options=["Datos", "EDA", "Modelos", "Predicción"],
        index=0,
    )

    if page == "Datos":
        datos.render(cfg)
    elif page == "EDA":
        eda.render(cfg)
    elif page == "Modelos":
        modelos.render(cfg)
    else:
        prediccion.render(cfg)


if __name__ == "__main__":  # pragma: no cover
    main()
