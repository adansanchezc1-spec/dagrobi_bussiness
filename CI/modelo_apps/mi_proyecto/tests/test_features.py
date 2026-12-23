"""Pruebas unitarias de ingeniería de características y análisis estadístico."""

from __future__ import annotations

import pandas as pd

from mi_proyecto.analysis.profiling import summarize_dataframe
from mi_proyecto.analysis.stats import compare_two_groups, correlation_summary
from mi_proyecto.features.build import add_derived_features, build_preprocessor


def test_features_preprocessor_and_stats() -> None:
    df = pd.DataFrame(
        {
            "feature_num_1": [10.0, 12.0, 11.0, 13.0, 30.0, 32.0, 31.0, 33.0],
            "feature_num_2": [2.0, 2.0, 2.0, 2.0, 3.0, 3.0, 3.0, 3.0],
            "feature_cat_1": ["A", "A", "A", "A", "B", "B", "B", "B"],
            "target": [0, 0, 0, 0, 1, 1, 1, 1],
        }
    )

    enriched = add_derived_features(df)
    assert "ratio_feature_num_1_feature_num_2" in enriched.columns

    preproc = build_preprocessor(["feature_num_1", "feature_num_2"], ["feature_cat_1"])
    transformed = preproc.fit_transform(enriched)
    assert transformed.shape == (8, 4)

    summary = summarize_dataframe(enriched)
    assert summary["rows"] == 8

    cmp_res = compare_two_groups(
        df.loc[df["target"] == 0, "feature_num_1"],
        df.loc[df["target"] == 1, "feature_num_1"],
    )
    assert cmp_res.significant_alpha_05 is True

    corr = correlation_summary(df, "feature_num_1", "feature_num_2")
    assert corr["correlation"] > 0.9
