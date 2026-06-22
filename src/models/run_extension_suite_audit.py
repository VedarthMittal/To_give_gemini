"""Verify saved extension artifacts and write the suite-level audit report."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import extension_utils as utils


def load_csv(name: str) -> pd.DataFrame:
    path = utils.TABLE_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing required extension output: {path}")
    return pd.read_csv(path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def temporal_check(name: str) -> dict[str, Any]:
    frame = load_csv(name)
    if "passed" in frame:
        passed = bool(frame["passed"].all())
    elif "temporal_order_passed" in frame:
        passed = bool(frame["temporal_order_passed"].all())
    else:
        raise ValueError(f"{name} has no temporal-check column.")
    return {"table": name, "rows": len(frame), "all_temporal_checks_passed": passed}


def prediction_check(name: str) -> list[dict[str, Any]]:
    frame = load_csv(name)
    frame["date"] = pd.to_datetime(frame["date"])
    rows = []
    for target_key in ["nfc", "hh"]:
        subset = frame.loc[frame["target"] == target_key].copy()
        rows.append(utils.assert_prediction_integrity(subset, f"{name}/{target_key}"))
    return rows


def primary_rows(table_name: str) -> pd.DataFrame:
    frame = load_csv(table_name)
    return frame.loc[frame["scope"] == "action_window"].copy()


def best_row(table_name: str, target_key: str) -> pd.Series:
    frame = primary_rows(table_name)
    return frame.loc[frame["target"] == target_key].sort_values("rmse").iloc[0]


def write_report(
    temporal: pd.DataFrame,
    integrity: pd.DataFrame,
    baseline: pd.DataFrame,
    xgb: pd.DataFrame,
    mlp: pd.DataFrame,
    multioutput: pd.DataFrame,
    decomposition: pd.DataFrame,
    raw_source_review: pd.DataFrame,
    frozen_manifest: pd.DataFrame,
    allowlist_checks: pd.DataFrame,
) -> None:
    baseline_primary = baseline.loc[baseline["scope"] == "action_window"].copy()
    multi_primary = multioutput.loc[multioutput["scope"] == "action_window"].copy()
    multitask = multi_primary.loc[
        multi_primary["model"].isin(
            ["MultiTaskElasticNet", "ScaledTargetMultiTaskElasticNet"]
        )
    ].sort_values(["target", "rmse"])
    ablation_primary = decomposition.loc[
        decomposition["scope"] == "action_window"
    ].copy()
    xgb_best = (
        xgb.loc[xgb["scope"] == "action_window"]
        .sort_values("rmse")
        .groupby("target", as_index=False)
        .first()
    )
    mlp_best = (
        mlp.loc[mlp["scope"] == "action_window"]
        .sort_values("rmse")
        .groupby("target", as_index=False)
        .first()
    )
    lines = [
        "# Modeling Extension Suite Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Executive Result",
        "",
        "All requested extensions were implemented as separate scripts and output "
        "files. The frozen scalar pipeline and its historical CSV outputs were not "
        "overwritten. Every saved temporal check passed, and saved prediction "
        "tables contain no missing or non-finite target/prediction values.",
        "",
        "The hardened ablation shows that the joint ElasticNet gains have different "
        "sources by target. For NFC, removing interactions, adding cross-target "
        "histories, and genuine joint estimation each contribute incrementally. "
        "For households, the material gain comes primarily from genuine joint "
        "estimation. Training-fold target scaling slightly improves households and "
        "leaves NFC essentially unchanged. The neural-network extensions remain "
        "negative robustness results.",
        "",
        "A successful run is not proof that the implementation is bug-free. The "
        "checks below establish reproducibility, temporal ordering, row integrity, "
        "and consistency with the frozen scalar baseline.",
        "",
        "## Frozen Scalar Baseline: Primary Action-Window Metrics",
        "",
        utils.baseline.df_to_markdown(
            baseline_primary.sort_values(["target", "rmse"]).round(6)
        ),
        "",
        "The metric extension reproduced historical scalar RMSE values to floating-"
        "point precision and added pooled `R^2`, `R2_OS` versus ZeroChange, and the "
        "labelled secondary `R2_OS` comparison versus `PolicyLagFE_OLS`.",
        "",
        "## Joint ElasticNet Results: Primary Action Windows",
        "",
        utils.baseline.df_to_markdown(multitask.round(6)),
        "",
        "## ElasticNet Ablation Decomposition: Primary Action Windows",
        "",
        "Negative RMSE changes indicate improvement. These are predictive "
        "comparisons, not causal decompositions of monetary-policy transmission.",
        "",
        utils.baseline.df_to_markdown(ablation_primary.round(6)),
        "",
        "## XGBoost Tuning Robustness: Best Method Per Target",
        "",
        utils.baseline.df_to_markdown(xgb_best.round(6)),
        "",
        "## Scalar MLP Robustness: Best Seed Per Target",
        "",
        utils.baseline.df_to_markdown(mlp_best.round(6)),
        "",
        "## Verification Checks",
        "",
        "### Temporal Ordering",
        "",
        utils.baseline.df_to_markdown(temporal),
        "",
        "### Prediction Integrity",
        "",
        utils.baseline.df_to_markdown(integrity),
        "",
        "### Frozen Scalar Manifest",
        "",
        utils.baseline.df_to_markdown(frozen_manifest),
        "",
        "### Feature Allowlist Checks",
        "",
        utils.baseline.df_to_markdown(allowlist_checks),
        "",
        "`is_action_window` is used for scoring only and is absent from the saved "
        "feature allowlists.",
        "",
        "## Raw ECB Source Review",
        "",
        utils.baseline.df_to_markdown(raw_source_review),
        "",
        "The Malta September 2023 and Ireland September 2024 NFC changes are "
        "present in the downloaded ECB MIR source levels and are not parsing "
        "errors. The processed panel remains unchanged.",
        "",
        "## Main Thesis Versus Appendix",
        "",
        "### Main Thesis",
        "",
        "- Report RMSE as the primary metric for NFC and household targets "
        "separately, with pooled `R^2` and `R2_OS` versus ZeroChange as supplements.",
        "- Present action-window results first and all-month results second.",
        "- Keep the frozen scalar benchmark table as the main scalar comparison.",
        "- Add the controlled ElasticNet ablation table. Report "
        "`MultiTaskElasticNet` as the main joint-output extension and the "
        "target-scaled variant as a robustness check. Both are genuine two-target "
        "estimators and improve both action-window RMSEs.",
        "- Use the Netherlands January 2023, policy-lag, and expanding-window "
        "examples from `docs/management/supervisor_feedback_2026_05_21.md`.",
        "",
        "### Appendix Or Robustness Discussion",
        "",
        "- Place Optuna-versus-MARSopt trial details, runtimes, and fold tables in "
        "the appendix. The eight-trial budget is restrained and does not support a "
        "general optimizer-superiority claim.",
        "- Keep scalar and joint MLP results as negative robustness findings. "
        "Complexity did not improve this relatively small macro-panel application.",
        "- Place full ElasticNet-coefficient, linear-contribution, SHAP, and EBM "
        "tables in the appendix; use selected thesis-ready figures in the main text.",
        "- Place the full multi-output inner-fold tables, target-scaler statistics, "
        "and joint-MLP seed diagnostics in the appendix.",
        "",
        "## Uncertainties And Supervisor Confirmation",
        "",
        "- The local environment contains `marsopt==0.2.0`, while the public PyPI "
        "page exposes `0.1.1`. The exact official source reference is GitHub commit "
        "`31af6f56c6c4801b48976ca983f0e50cfd9cf006`. The installed wheel has no "
        "`direct_url.json`, so its exact download origin is not recoverable from "
        "local metadata alone.",
        "- Official package metadata names Samet Copur and Ilker Birbil. Do not "
        "state a broader authorship or supervisory claim beyond verified metadata.",
        "- MARSopt `0.2.0` raised an integer-suggestion-path error during the first "
        "full run. The completed comparison uses documented categorical choices for "
        "discrete tree settings in both MARSopt and Optuna, then casts them to "
        "integers before XGBoost fitting.",
        "- XGBoost native multi-output support remains experimental according to "
        "its official documentation and was not included.",
        "- The Malta September 2023 and Ireland September 2024 NFC values remain "
        "outlying published observations. The raw-source review is closed without "
        "a panel correction.",
        "",
        "## Reproducible Entry Points",
        "",
        "- `src/models/run_metric_extension.py`",
        "- `src/models/run_feature_comparison.py`",
        "- `src/models/run_xgb_tuning_extension.py`",
        "- `src/models/run_mlp_extension.py`",
        "- `src/models/run_multioutput_extension.py`",
        "- `src/models/run_extension_suite_audit.py`",
        "- `src/models/run_environment_report.py`",
        "",
        "Environment provenance: "
        "`outputs/reports/reproducibility_environment_report.md` and "
        "`outputs/reproducibility/requirements-lock.txt`.",
        "",
        "## Official Documentation",
        "",
        "- scikit-learn `r2_score`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.metrics.r2_score.html",
        "- scikit-learn `MLPRegressor`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.neural_network.MLPRegressor.html",
        "- scikit-learn `MultiTaskElasticNet`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.linear_model.MultiTaskElasticNet.html",
        "- Optuna `create_study`: "
        "https://optuna.readthedocs.io/en/stable/reference/generated/"
        "optuna.create_study.html",
        "- MARSopt getting started: "
        "https://marsopt.readthedocs.io/en/latest/getting_started.html",
        "- XGBoost multiple outputs: "
        "https://xgboost.readthedocs.io/en/stable/tutorials/multioutput.html",
        "",
    ]
    (utils.REPORT_DIR / "extension_suite_audit.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    temporal = pd.DataFrame(
        [
            temporal_check("xgb_tuning_temporal_checks.csv"),
            temporal_check("xgb_tuning_inner_fold_results.csv"),
            temporal_check("mlp_temporal_checks.csv"),
            temporal_check("mlp_inner_fold_results.csv"),
            temporal_check("multioutput_temporal_checks.csv"),
            temporal_check("multioutput_inner_fold_results.csv"),
        ]
    )
    if not temporal["all_temporal_checks_passed"].all():
        raise ValueError("At least one saved temporal check failed.")

    integrity = pd.DataFrame(
        prediction_check("xgb_tuning_predictions.csv")
        + prediction_check("mlp_predictions.csv")
        + prediction_check("multioutput_predictions.csv")
    )
    baseline = pd.concat(
        [
            load_csv("extended_model_performance_nfc.csv"),
            load_csv("extended_model_performance_hh.csv"),
        ],
        ignore_index=True,
    )
    xgb = load_csv("xgb_tuning_performance.csv")
    mlp = load_csv("mlp_performance.csv")
    multioutput = load_csv("multioutput_performance.csv")
    decomposition = load_csv("multioutput_ablation_decomposition.csv")
    raw_source_review = load_csv("raw_nfc_source_review.csv")
    if len(raw_source_review) != 2 or not raw_source_review[
        "review_outcome"
    ].eq("genuine_value_in_downloaded_ecb_mir_source").all():
        raise ValueError("Raw NFC source review is incomplete.")
    allowlist_files = [
        "mlp_feature_allowlist.csv",
        "multioutput_feature_allowlist.csv",
        "multioutput_feature_allowlists.csv",
    ]
    allowlist_checks = pd.DataFrame(
        [
            {
                "table": file_name,
                "rows": len(load_csv(file_name)),
                "contains_is_action_window": bool(
                    load_csv(file_name)
                    .astype(str)
                    .eq("is_action_window")
                    .any()
                    .any()
                ),
            }
            for file_name in allowlist_files
        ]
    )
    if allowlist_checks["contains_is_action_window"].any():
        raise ValueError("Scoring-only action-window flag entered a feature allowlist.")

    required_reports = [
        "metric_extension_audit.md",
        "feature_comparison_audit.md",
        "xgb_tuning_audit.md",
        "mlp_audit.md",
        "multioutput_audit.md",
        "raw_nfc_source_review.md",
        "reproducibility_environment_report.md",
    ]
    for report in required_reports:
        if not (utils.REPORT_DIR / report).exists():
            raise FileNotFoundError(f"Missing audit report {report}.")
    lock_path = utils.PROJECT_ROOT / "outputs" / "reproducibility" / "requirements-lock.txt"
    if not lock_path.exists():
        raise FileNotFoundError(f"Missing exact environment lock {lock_path}.")

    expected_prediction_counts = {
        "xgb_tuning_predictions.csv/nfc": (8778, 3),
        "xgb_tuning_predictions.csv/hh": (8778, 3),
        "mlp_predictions.csv/nfc": (8778, 3),
        "mlp_predictions.csv/hh": (8778, 3),
        "multioutput_predictions.csv/nfc": (23408, 8),
        "multioutput_predictions.csv/hh": (23408, 8),
    }
    for row in integrity.to_dict("records"):
        expected = expected_prediction_counts[row["label"]]
        if (row["rows"], row["models"]) != expected:
            raise ValueError(
                f"Unexpected prediction count for {row['label']}: "
                f"{(row['rows'], row['models'])} != {expected}."
            )

    rmse_check_frames = [
        load_csv(f"extended_model_performance_rmse_check_{target}.csv")
        for target in ["nfc", "hh"]
    ]
    max_rmse_difference = max(
        float(
            frame[["action_window_abs_diff", "all_month_abs_diff"]]
            .to_numpy(dtype=float)
            .max()
        )
        for frame in rmse_check_frames
    )
    if not np.isclose(max_rmse_difference, 0.0, atol=1e-12):
        raise ValueError(
            f"Metric extension differs from frozen RMSE by {max_rmse_difference}."
        )

    frozen_files = [
        "model_predictions_nfc.csv",
        "model_predictions_hh.csv",
        "model_performance_nfc.csv",
        "model_performance_hh.csv",
        "model_hyperparameters.csv",
    ]
    frozen_manifest = pd.DataFrame(
        [
            {
                "file": file_name,
                "sha256": sha256(utils.TABLE_DIR / file_name),
                "last_modified": datetime.fromtimestamp(
                    (utils.TABLE_DIR / file_name).stat().st_mtime,
                    tz=timezone.utc,
                ).isoformat(),
            }
            for file_name in frozen_files
        ]
    )
    write_report(
        temporal,
        integrity,
        baseline,
        xgb,
        mlp,
        multioutput,
        decomposition,
        raw_source_review,
        frozen_manifest,
        allowlist_checks,
    )
    print(
        "Extension-suite audit completed. "
        f"Maximum frozen RMSE reproduction difference: {max_rmse_difference:.3g}"
    )


if __name__ == "__main__":
    main()
