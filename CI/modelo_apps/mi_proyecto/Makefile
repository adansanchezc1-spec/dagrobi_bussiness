.PHONY: install data train app test lint

PYTHON ?= python

install:
	$(PYTHON) -m pip install -e ".[dev]"

data:
	$(PYTHON) -c "from mi_proyecto.config import load_config; from mi_proyecto.data.load import load_csv; print('Configuracion cargada:', load_config().paths.raw_dir)"

train:
	$(PYTHON) -m mi_proyecto.models.train

app:
	streamlit run app/streamlit_app.py

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check src app tests
