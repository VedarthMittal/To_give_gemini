"""Run modest scalar MLP robustness benchmarks with chronological validation."""

from __future__ import annotations

import json
import time
import warnings
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor

import extension_utils as utils

ARCHITECTURES = [(16,), (32,), (32, 16)]
SEEDS = [42, 123, 2026]
SELECTION_SEED = 42


def architecture_text(architecture: tuple[int, ...]) -> str:
    return json.dumps(list(architecture))


def estimator(architecture: tuple[int, ...], seed: int) -> MLPRegressor:
    return MLPRegressor(
        hidden_layer_sizes=architecture,
        activation="relu",
        solver="adam",
        alpha=0.001,
        learning_rate_init=0.001,
        max_iter=400,
        early_stopping=False,
        random_state=seed,
    )


def fit_predict(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    target_col: str,
    features: list[str],
    countries: list[str],
    architecture: tuple[int, ...],
    seed: int,
) -> tuple[np.ndarray, int]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        predictions, _ = utils.fit_scaled_model(
            train,
            test,
            [target_col],
            features,
            estimator(architecture, seed),
            countries,
        )
    convergence_warnings = sum(
        issubclass(item.category, ConvergenceWarning) for item in caught
    )
    return np.asarray(predictions), int(convergence_warnings)


def choose_architecture(
    outer_train: pd.DataFrame,
    *,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[tuple[int, ...], float, list[dict[str, Any]], list[dict[str, Any]]]:
    trials = []
    fold_rows = []
    for architecture in ARCHITECTURES:
        scores = []
        warning_count = 0
        started = time.perf_counter()
        for validation_year, inner_train, inner_validation, temporal in utils.inner_year_splits(
            outer_train,
            outer_test_year=outer_test_year,
            target_cols=[target_col],
        ):
            predictions, fit_warnings = fit_predict(
                inner_train,
                inner_validation,
                target_col=target_col,
                features=features,
                countries=countries,
                architecture=architecture,
                seed=SELECTION_SEED,
            )
            score, scope, action_obs = utils.validation_rmse(
                inner_validation,
                inner_validation[target_col].to_numpy(dtype=float),
                predictions,
            )
            scores.append(score)
            warning_count += fit_warnings
            fold_rows.append(
                {
                    "target": target_key,
                    "test_year": outer_test_year,
                    "architecture": architecture_text(architecture),
                    "selection_seed": SELECTION_SEED,
                    "validation_year": validation_year,
                    "rmse": score,
                    "scoring_scope": scope,
                    "action_window_obs": action_obs,
                    "convergence_warnings": fit_warnings,
                    "train_end": temporal["train_end"],
                    "validation_start": temporal["evaluation_start"],
                    "temporal_order_passed": temporal["passed"],
                }
            )
        trials.append(
            {
                "target": target_key,
                "test_year": outer_test_year,
                "architecture": architecture_text(architecture),
                "selection_seed": SELECTION_SEED,
                "mean_inner_rmse": float(np.mean(scores)),
                "runtime_seconds": time.perf_counter() - started,
                "convergence_warnings": warning_count,
            }
        )
    best = min(trials, key=lambda row: row["mean_inner_rmse"])
    architecture = tuple(json.loads(best["architecture"]))
    return architecture, float(best["mean_inner_rmse"]), trials, fold_rows


def write_audit(
    performance: pd.DataFrame,
    stability: pd.DataFrame,
    trials: pd.DataFrame,
    inner_folds: pd.DataFrame,
    selected: pd.DataFrame,
    temporal: pd.DataFrame,
    integrity: list[dict[str, Any]],
) -> None:
    primary = performance.loc[performance["scope"] == "action_window"].sort_values(
        ["target", "rmse"]
    )
    secondary = performance.loc[performance["scope"] == "all_months"].sort_values(
        ["target", "rmse"]
    )
    lines = [
        "# MLP Extension Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Design",
        "",
        "This extension treats a shallow `sklearn.neural_network.MLPRegressor` as "
        "a robustness benchmark. The candidate architectures are `(16,)`, "
        "`(32,)`, and `(32, 16)`. They are intentionally small for the macro-panel "
        "sample.",
        "",
        "For each outer year, architecture selection uses the three preceding "
        "chronological inner-validation years and seed `42`. The selected "
        "architecture is then refit with seeds `42`, `123`, and `2026`. "
        "Preprocessing is refit inside every training fold: median imputation, "
        "missing indicators, numeric standardization, and country encoding. "
        "`early_stopping=False`, so sklearn does not create a random internal "
        "validation split.",
        "",
        "The action-window flag is used for scoring only and is absent from the "
        "feature allowlist. Complexity is not assumed to improve performance.",
        "",
        "## Temporal Checks",
        "",
        f"Outer checks passed: `{bool(temporal['passed'].all())}`. Inner checks "
        f"passed: `{bool(inner_folds['temporal_order_passed'].all())}`.",
        "",
        "## Prediction Integrity",
        "",
        utils.baseline.df_to_markdown(pd.DataFrame(integrity)),
        "",
        "## Primary: Action Windows",
        "",
        utils.baseline.df_to_markdown(primary.round(6)),
        "",
        "## Secondary: All Months",
        "",
        utils.baseline.df_to_markdown(secondary.round(6)),
        "",
        "## Seed Stability",
        "",
        utils.baseline.df_to_markdown(stability.round(6)),
        "",
        "## Fit Diagnostics",
        "",
        f"Architecture-trial convergence warnings: "
        f"`{int(trials['convergence_warnings'].sum())}`. Final-fit convergence "
        f"warnings: `{int(selected['final_fit_convergence_warnings'].sum())}`.",
        "",
        "A convergence warning does not by itself invalidate a fit, but it is "
        "recorded for transparency and is a reason to treat this model as a "
        "robustness benchmark rather than the thesis centrepiece.",
        "",
        "## Official Documentation",
        "",
        "- scikit-learn `MLPRegressor`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.neural_network.MLPRegressor.html",
        "",
    ]
    (utils.REPORT_DIR / "mlp_audit.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    panel = utils.load_panel()
    countries = utils.countries_from(panel)
    prediction_frames = []
    all_trials = []
    all_inner_folds = []
    selected_rows = []
    temporal_rows = []
    allowlist_rows = []

    for target_key in ["nfc", "hh"]:
        target_col = utils.baseline.TARGETS[target_key]["target"]
        features = utils.baseline.base_features_for_target(target_key)
        allowlist_rows.extend(
            {"target": target_key, "feature": feature} for feature in features
        )
        for test_year in utils.OUTER_TEST_YEARS:
            outer_train = panel.loc[panel["year"] < test_year].copy()
            outer_test = panel.loc[
                (panel["year"] == test_year) & panel[target_col].notna()
            ].copy()
            temporal_rows.append(
                utils.assert_temporal_order(
                    outer_train,
                    outer_test,
                    split_name=f"mlp_{target_key}_outer_{test_year}",
                )
            )
            architecture, score, trials, inner_folds = choose_architecture(
                outer_train,
                outer_test_year=test_year,
                target_key=target_key,
                target_col=target_col,
                features=features,
                countries=countries,
            )
            all_trials.extend(trials)
            all_inner_folds.extend(inner_folds)
            for seed in SEEDS:
                started = time.perf_counter()
                predictions, fit_warnings = fit_predict(
                    outer_train,
                    outer_test,
                    target_col=target_col,
                    features=features,
                    countries=countries,
                    architecture=architecture,
                    seed=seed,
                )
                prediction_frames.append(
                    utils.prediction_frame(
                        outer_test,
                        target_key=target_key,
                        target_col=target_col,
                        model_name=f"MLP_seed_{seed}",
                        test_year=test_year,
                        y_pred=predictions,
                    )
                )
                selected_rows.append(
                    {
                        "target": target_key,
                        "test_year": test_year,
                        "seed": seed,
                        "selected_architecture": architecture_text(architecture),
                        "selected_mean_inner_rmse": score,
                        "selection_seed": SELECTION_SEED,
                        "early_stopping": False,
                        "outer_fit_runtime_seconds": time.perf_counter() - started,
                        "final_fit_convergence_warnings": fit_warnings,
                    }
                )

    predictions = pd.concat(prediction_frames, ignore_index=True)
    trials = pd.DataFrame(all_trials)
    inner_folds = pd.DataFrame(all_inner_folds)
    selected = pd.DataFrame(selected_rows)
    temporal = pd.DataFrame(temporal_rows)
    allowlist = pd.DataFrame(allowlist_rows)
    integrity = []
    performance_frames = []
    fold_performance_frames = []
    for target_key in ["nfc", "hh"]:
        target_predictions = predictions.loc[predictions["target"] == target_key].copy()
        integrity.append(
            utils.assert_prediction_integrity(
                target_predictions, f"mlp predictions/{target_key}"
            )
        )
        performance_frames.append(utils.performance_table(target_predictions, target_key))
        fold_performance_frames.append(
            utils.performance_table(target_predictions, target_key, include_fold=True)
        )
    performance = pd.concat(performance_frames, ignore_index=True)
    fold_performance = pd.concat(fold_performance_frames, ignore_index=True)
    performance["seed"] = performance["model"].str.rsplit("_", n=1).str[-1].astype(int)
    stability = (
        performance.groupby(["target", "scope"], as_index=False)
        .agg(
            rmse_mean=("rmse", "mean"),
            rmse_std=("rmse", "std"),
            rmse_min=("rmse", "min"),
            rmse_max=("rmse", "max"),
            r2_mean=("r2", "mean"),
            r2_os_vs_zero_change_mean=("r2_os_vs_zero_change", "mean"),
        )
        .sort_values(["target", "scope"])
    )

    predictions.to_csv(utils.TABLE_DIR / "mlp_predictions.csv", index=False)
    performance.to_csv(utils.TABLE_DIR / "mlp_performance.csv", index=False)
    fold_performance.to_csv(
        utils.TABLE_DIR / "mlp_performance_by_fold.csv", index=False
    )
    stability.to_csv(utils.TABLE_DIR / "mlp_seed_stability.csv", index=False)
    trials.to_csv(utils.TABLE_DIR / "mlp_architecture_trials.csv", index=False)
    inner_folds.to_csv(utils.TABLE_DIR / "mlp_inner_fold_results.csv", index=False)
    selected.to_csv(
        utils.TABLE_DIR / "mlp_selected_hyperparameters.csv", index=False
    )
    temporal.to_csv(utils.TABLE_DIR / "mlp_temporal_checks.csv", index=False)
    allowlist.to_csv(utils.TABLE_DIR / "mlp_feature_allowlist.csv", index=False)
    write_audit(
        performance, stability, trials, inner_folds, selected, temporal, integrity
    )
    print("MLP extension completed with three final-fit seeds.")


if __name__ == "__main__":
    main()
