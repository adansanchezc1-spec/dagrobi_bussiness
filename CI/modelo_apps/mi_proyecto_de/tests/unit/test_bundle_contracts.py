"""Validación estructural de databricks.yml, recursos DABs y workflows CI/CD."""

from __future__ import annotations

from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parents[2]


def test_databricks_bundle_and_resources_yaml_are_valid() -> None:
    bundle = yaml.safe_load((_ROOT / "databricks.yml").read_text(encoding="utf-8"))
    assert bundle["bundle"]["name"] == "mi_proyecto_de"
    assert set(bundle["targets"]) >= {"dev", "prod"}
    assert bundle["targets"]["dev"]["mode"] == "development"
    assert bundle["targets"]["prod"]["mode"] == "production"

    pipeline_yml = yaml.safe_load(
        (_ROOT / "resources" / "etl.pipeline.yml").read_text(encoding="utf-8")
    )
    sdp = pipeline_yml["resources"]["pipelines"]["etl_ventas_sdp"]
    assert sdp["serverless"] is True
    assert sdp["photon"] is True

    job_yml = yaml.safe_load((_ROOT / "resources" / "etl.job.yml").read_text(encoding="utf-8"))
    job = job_yml["resources"]["jobs"]["etl_orchestrator"]
    assert job["performance_target"] == "STANDARD"
    task_keys = [t["task_key"] for t in job["tasks"]]
    assert task_keys == ["extract_from_api", "run_medallion_pipeline"]

    cat_yml = yaml.safe_load((_ROOT / "resources" / "catalog.yml").read_text(encoding="utf-8"))
    assert "schemas" in cat_yml["resources"] and "volumes" in cat_yml["resources"]
