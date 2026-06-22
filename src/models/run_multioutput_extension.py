"""Predict NFC and household monthly changes jointly with native joint models."""

from __future__ import annotations

import itertools
import json
import time
import warnings
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import ElasticNet, MultiTaskElasticNet
from sklearn.neural_network import MLPRegressor

import extension_utils as utils

TARGET_KEYS = ["nfc", "hh"]
TARGET_COLS = [utils.baseline.TARGETS[key]["target"] for key in TARGET_KEYS]
MLP_ARCHITECTURES = [(16,), (32,), (32, 16)]
MLP_SEEDS = [42, 123, 2026]
SELECTION_SEED = 42
ELASTICNET_CANDIDATES = [
    {"alpha": alpha, "l1_ratio": l1_ratio}
    for alpha, l1_ratio in itertools.product([0.001, 0.01, 0.1], [0.2, 0.8])
]


def params_text(params: dict[str, Any]) -> str:
    return json.dumps(params, sort_keys=True)


def architecture_text(architecture: tuple[int, ...]) -> str:
    return json.dumps(list(architecture))


def multitask_estimator(params: dict[str, Any]) -> MultiTaskElasticNet:
    return MultiTaskElasticNet(
        alpha=params["alpha"],
        l1_ratio=params["l1_ratio"],
        max_iter=20000,
        random_state=SELECTION_SEED,
    )


def scalar_elasticnet_estimator(params: dict[str, Any]) -> ElasticNet:
    return ElasticNet(
        alpha=params["alpha"],
        l1_ratio=params["l1_ratio"],
        max_iter=20000,
        random_state=SELECTION_SEED,
    )


def mlp_estimator(architecture: tuple[int, ...], seed: int) -> MLPRegressor:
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


def fit_joint(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    features: list[str],
    countries: list[str],
    estimator: Any,
) -> tuple[np.ndarray, int]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        predictions, _ = utils.fit_scaled_model(
            train, test, TARGET_COLS, features, estimator, countries
        )
    convergence_warnings = sum(
        issubclass(item.category, ConvergenceWarning) for item in caught
    )
    predictions = np.asarray(predictions)
    if predictions.ndim != 2 or predictions.shape[1] != len(TARGET_COLS):
        raise ValueError(f"Expected a two-output prediction array, got {predictions.shape}.")
    return predictions, int(convergence_warnings)


def fit_target_scaled_joint(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    features: list[str],
    countries: list[str],
    estimator: Any,
) -> tuple[np.ndarray, int, dict[str, list[float]]]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        predictions, _, target_stats = (
            utils.fit_scaled_model_with_target_scaling(
                train, test, TARGET_COLS, features, estimator, countries
            )
        )
    convergence_warnings = sum(
        issubclass(item.category, ConvergenceWarning) for item in caught
    )
    predictions = np.asarray(predictions)
    if predictions.ndim != 2 or predictions.shape[1] != len(TARGET_COLS):
        raise ValueError(f"Expected a two-output prediction array, got {predictions.shape}.")
    return predictions, int(convergence_warnings), target_stats


def fit_scalar_elasticnet(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    target_col: str,
    features: list[str],
    countries: list[str],
    params: dict[str, Any],
) -> np.ndarray:
    predictions, _ = utils.fit_scaled_model(
        train,
        test,
        [target_col],
        features,
        scalar_elasticnet_estimator(params),
        countries,
    )
    return np.asarray(predictions)


def joint_validation_scores(
    validation: pd.DataFrame, predictions: np.ndarray
) -> tuple[float, list[dict[str, Any]]]:
    rows = []
    for index, target_key in enumerate(TARGET_KEYS):
        target_col = utils.baseline.TARGETS[target_key]["target"]
        score, scope, action_obs = utils.validation_rmse(
            validation,
            validation[target_col].to_numpy(dtype=float),
            predictions[:, index],
        )
        rows.append(
            {
                "target": target_key,
                "rmse": score,
                "scoring_scope": scope,
                "action_window_obs": action_obs,
            }
        )
    return float(np.mean([row["rmse"] for row in rows])), rows


def choose_scalar_elasticnet(
    outer_train: pd.DataFrame,
    *,
    outer_test_year: int,
    target_key: str,
    model_name: str,
    features: list[str],
    countries: list[str],
) -> tuple[dict[str, Any], float, list[dict[str, Any]], list[dict[str, Any]]]:
    target_col = utils.baseline.TARGETS[target_key]["target"]
    trials = []
    fold_rows = []
    for params in ELASTICNET_CANDIDATES:
        scores = []
        started = time.perf_counter()
        for validation_year, inner_train, inner_validation, temporal in utils.inner_year_splits(
            outer_train,
            outer_test_year=outer_test_year,
            target_cols=TARGET_COLS,
        ):
            predictions = fit_scalar_elasticnet(
                inner_train,
                inner_validation,
                target_col=target_col,
                features=features,
                countries=countries,
                params=params,
            )
            score, scope, action_obs = utils.validation_rmse(
                inner_validation,
                inner_validation[target_col].to_numpy(dtype=float),
                predictions,
            )
            scores.append(score)
            fold_rows.append(
                {
                    "model": model_name,
                    "test_year": outer_test_year,
                    "candidate": params_text(params),
                    "validation_year": validation_year,
                    "target": target_key,
                    "rmse": score,
                    "scoring_scope": scope,
                    "action_window_obs": action_obs,
                    "convergence_warnings": 0,
                    "train_end": temporal["train_end"],
                    "validation_start": temporal["evaluation_start"],
                    "temporal_order_passed": temporal["passed"],
                }
            )
        trials.append(
            {
                "model": model_name,
                "target": target_key,
                "test_year": outer_test_year,
                "candidate": params_text(params),
                "mean_inner_target_rmse": float(np.mean(scores)),
                "runtime_seconds": time.perf_counter() - started,
                "convergence_warnings": 0,
            }
        )
    best = min(trials, key=lambda row: row["mean_inner_target_rmse"])
    return (
        json.loads(best["candidate"]),
        float(best["mean_inner_target_rmse"]),
        trials,
        fold_rows,
    )


def choose_multitask_elasticnet(
    outer_train: pd.DataFrame,
    *,
    outer_test_year: int,
    features: list[str],
    countries: list[str],
    model_name: str,
    scale_targets: bool,
) -> tuple[dict[str, Any], float, list[dict[str, Any]], list[dict[str, Any]]]:
    trials = []
    fold_rows = []
    for params in ELASTICNET_CANDIDATES:
        scores = []
        warning_count = 0
        started = time.perf_counter()
        for validation_year, inner_train, inner_validation, temporal in utils.inner_year_splits(
            outer_train,
            outer_test_year=outer_test_year,
            target_cols=TARGET_COLS,
        ):
            if scale_targets:
                predictions, fit_warnings, _ = fit_target_scaled_joint(
                    inner_train,
                    inner_validation,
                    features=features,
                    countries=countries,
                    estimator=multitask_estimator(params),
                )
            else:
                predictions, fit_warnings = fit_joint(
                    inner_train,
                    inner_validation,
                    features=features,
                    countries=countries,
                    estimator=multitask_estimator(params),
                )
            aggregate, target_scores = joint_validation_scores(
                inner_validation, predictions
            )
            scores.append(aggregate)
            warning_count += fit_warnings
            for row in target_scores:
                fold_rows.append(
                    {
                        "model": model_name,
                        "test_year": outer_test_year,
                        "candidate": params_text(params),
                        "validation_year": validation_year,
                        "aggregate_mean_target_rmse": aggregate,
                        **row,
                        "convergence_warnings": fit_warnings,
                        "train_end": temporal["train_end"],
                        "validation_start": temporal["evaluation_start"],
                        "temporal_order_passed": temporal["passed"],
                    }
                )
        trials.append(
            {
                "model": model_name,
                "test_year": outer_test_year,
                "candidate": params_text(params),
                "mean_inner_target_rmse": float(np.mean(scores)),
                "runtime_seconds": time.perf_counter() - started,
                "convergence_warnings": warning_count,
            }
        )
    best = min(trials, key=lambda row: row["mean_inner_target_rmse"])
    return (
        json.loads(best["candidate"]),
        float(best["mean_inner_target_rmse"]),
        trials,
        fold_rows,
    )


def choose_joint_mlp(
    outer_train: pd.DataFrame,
    *,
    outer_test_year: int,
    features: list[str],
    countries: list[str],
) -> tuple[tuple[int, ...], float, list[dict[str, Any]], list[dict[str, Any]]]:
    trials = []
    fold_rows = []
    for architecture in MLP_ARCHITECTURES:
        scores = []
        warning_count = 0
        started = time.perf_counter()
        for validation_year, inner_train, inner_validation, temporal in utils.inner_year_splits(
            outer_train,
            outer_test_year=outer_test_year,
            target_cols=TARGET_COLS,
        ):
            predictions, fit_warnings = fit_joint(
                inner_train,
                inner_validation,
                features=features,
                countries=countries,
                estimator=mlp_estimator(architecture, SELECTION_SEED),
            )
            aggregate, target_scores = joint_validation_scores(
                inner_validation, predictions
            )
            scores.append(aggregate)
            warning_count += fit_warnings
            for row in target_scores:
                fold_rows.append(
                    {
                        "model": "JointMLP",
                        "test_year": outer_test_year,
                        "candidate": architecture_text(architecture),
                        "validation_year": validation_year,
                        "aggregate_mean_target_rmse": aggregate,
                        **row,
                        "convergence_warnings": fit_warnings,
                        "train_end": temporal["train_end"],
                        "validation_start": temporal["evaluation_start"],
                        "temporal_order_passed": temporal["passed"],
                    }
                )
        trials.append(
            {
                "model": "JointMLP",
                "test_year": outer_test_year,
                "candidate": architecture_text(architecture),
                "mean_inner_target_rmse": float(np.mean(scores)),
                "runtime_seconds": time.perf_counter() - started,
                "convergence_warnings": warning_count,
            }
        )
    best = min(trials, key=lambda row: row["mean_inner_target_rmse"])
    return (
        tuple(json.loads(best["candidate"])),
        float(best["mean_inner_target_rmse"]),
        trials,
        fold_rows,
    )


def append_joint_predictions(
    prediction_frames: list[pd.DataFrame],
    outer_test: pd.DataFrame,
    *,
    test_year: int,
    model_name: str,
    predictions: np.ndarray,
) -> None:
    for index, target_key in enumerate(TARGET_KEYS):
        prediction_frames.append(
            utils.prediction_frame(
                outer_test,
                target_key=target_key,
                target_col=utils.baseline.TARGETS[target_key]["target"],
                model_name=model_name,
                test_year=test_year,
                y_pred=predictions[:, index],
            )
        )


def ablation_decomposition(performance: pd.DataFrame) -> pd.DataFrame:
    comparison_order = [
        "OriginalScalarElasticNet",
        "OwnTargetBaseElasticNet",
        "SharedCrossTargetBaseElasticNet",
        "MultiTaskElasticNet",
        "ScaledTargetMultiTaskElasticNet",
    ]
    labels = {
        "OriginalScalarElasticNet": "Original scalar ElasticNet with own-target interactions",
        "OwnTargetBaseElasticNet": "Remove pre-specified interactions",
        "SharedCrossTargetBaseElasticNet": "Add cross-target lagged histories to scalar model",
        "MultiTaskElasticNet": "Replace separate scalar fits with genuine joint estimation",
        "ScaledTargetMultiTaskElasticNet": "Scale both targets inside each training fold",
    }
    rows = []
    for target_key in TARGET_KEYS:
        for scope in ["action_window", "all_months"]:
            subset = performance.loc[
                (performance["target"] == target_key)
                & (performance["scope"] == scope)
                & performance["model"].isin(comparison_order)
            ].set_index("model")
            original_rmse = float(subset.loc["OriginalScalarElasticNet", "rmse"])
            previous_rmse = None
            for model_name in comparison_order:
                rmse = float(subset.loc[model_name, "rmse"])
                rows.append(
                    {
                        "target": target_key,
                        "scope": scope,
                        "model": model_name,
                        "comparison_step": labels[model_name],
                        "rmse": rmse,
                        "rmse_change_vs_original_scalar": rmse - original_rmse,
                        "rmse_change_vs_previous_step": (
                            np.nan if previous_rmse is None else rmse - previous_rmse
                        ),
                    }
                )
                previous_rmse = rmse
    return pd.DataFrame(rows)


def write_audit(
    performance: pd.DataFrame,
    aggregate: pd.DataFrame,
    decomposition: pd.DataFrame,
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
        "# Multi-Output Extension Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Design",
        "",
        "This extension compares controlled scalar ElasticNet ablations with NFC "
        "and household monthly lending-rate changes predicted jointly as a "
        "two-value target. The genuinely joint estimators are `MultiTaskElasticNet`, "
        "a target-scaled `MultiTaskElasticNet` robustness variant, and a native "
        "two-output `MLPRegressor`.",
        "",
        "The shared explicit allowlist contains lagged policy, market, macro, "
        "concentration, and both dependent-variable history features. Fold-specific "
        "imputation, missing indicators, standardization, and country encoding are "
        "fit on training rows only. The action-window flag is used only for scoring.",
        "",
        "Every ElasticNet comparison uses the same alpha/l1-ratio grid, "
        "chronological outer folds, three inner validation years, fold-specific "
        "preprocessing, and scoring rules. Scalar ablations are fitted separately "
        "for each target on the same joint-eligible rows. Joint-model parameter "
        "selection minimizes the mean of the two target-specific inner-fold RMSE "
        "values. Target-specific metrics remain primary because an aggregate can "
        "hide weak performance for one target.",
        "",
        "Both targets are percentage-point changes, but NFC changes have higher "
        "variance than household changes. `ScaledTargetMultiTaskElasticNet` "
        "standardizes each target using training-fold statistics only, fits the "
        "joint estimator on scaled targets, and inverse-transforms predictions "
        "before scoring. It tests whether unequal target variability materially "
        "affects the conclusion.",
        "",
        "XGBoost multi-output regression was not added. Its official documentation "
        "describes multi-output support as work in progress. "
        "`MultiOutputRegressor(XGBoost)` was also not used because it fits separate "
        "target estimators internally and is not evidence of genuine joint learning.",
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
        "## Primary Target-Specific Results: Action Windows",
        "",
        utils.baseline.df_to_markdown(primary.round(6)),
        "",
        "## Secondary Target-Specific Results: All Months",
        "",
        utils.baseline.df_to_markdown(secondary.round(6)),
        "",
        "## Secondary Aggregate",
        "",
        utils.baseline.df_to_markdown(aggregate.round(6)),
        "",
        "## ElasticNet Ablation Decomposition",
        "",
        "Negative RMSE changes indicate improvement. The cross-target-predictor "
        "step compares separate scalar estimators under different feature sets. "
        "The joint-estimation step holds the shared feature allowlist fixed and "
        "changes separate scalar estimation to genuine joint estimation.",
        "",
        utils.baseline.df_to_markdown(decomposition.round(6)),
        "",
        "These comparisons describe predictive performance. They do not identify "
        "causal transmission channels.",
        "",
        "## Joint MLP Seed Stability",
        "",
        utils.baseline.df_to_markdown(stability.round(6)),
        "",
        "## Fit Diagnostics",
        "",
        f"Trial convergence warnings: `{int(trials['convergence_warnings'].sum())}`. "
        f"Final-fit convergence warnings: "
        f"`{int(selected['final_fit_convergence_warnings'].sum())}`.",
        "",
        "## Official Documentation",
        "",
        "- scikit-learn `MultiTaskElasticNet`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.linear_model.MultiTaskElasticNet.html",
        "- scikit-learn `MLPRegressor`: "
        "https://scikit-learn.org/stable/modules/generated/"
        "sklearn.neural_network.MLPRegressor.html",
        "- XGBoost multiple outputs: "
        "https://xgboost.readthedocs.io/en/stable/tutorials/multioutput.html",
        "",
    ]
    (utils.REPORT_DIR / "multioutput_audit.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    panel = utils.load_panel()
    countries = utils.countries_from(panel)
    features = utils.multioutput_features()
    prediction_frames = []
    all_trials = []
    all_inner_folds = []
    selected_rows = []
    temporal_rows = []
    allowlist_rows = []
    scalar_variants = {
        "OriginalScalarElasticNet": lambda target_key: (
            utils.baseline.elasticnet_features_for_target(target_key)
        ),
        "OwnTargetBaseElasticNet": lambda target_key: (
            utils.baseline.base_features_for_target(target_key)
        ),
        "SharedCrossTargetBaseElasticNet": lambda target_key: features,
    }
    for model_name, feature_builder in scalar_variants.items():
        for target_key in TARGET_KEYS:
            allowlist_rows.extend(
                {
                    "model": model_name,
                    "target": target_key,
                    "feature": feature,
                }
                for feature in feature_builder(target_key)
            )
    for model_name in [
        "MultiTaskElasticNet",
        "ScaledTargetMultiTaskElasticNet",
        "JointMLP",
    ]:
        allowlist_rows.extend(
            {"model": model_name, "target": "joint", "feature": feature}
            for feature in features
        )

    for test_year in utils.OUTER_TEST_YEARS:
        outer_train = panel.loc[panel["year"] < test_year].copy()
        outer_train_joint = outer_train.loc[
            outer_train[TARGET_COLS].notna().all(axis=1)
        ].copy()
        outer_test = panel.loc[
            (panel["year"] == test_year) & panel[TARGET_COLS].notna().all(axis=1)
        ].copy()
        temporal_rows.append(
            utils.assert_temporal_order(
                outer_train, outer_test, split_name=f"multioutput_outer_{test_year}"
            )
        )

        for model_name, feature_builder in scalar_variants.items():
            for target_key in TARGET_KEYS:
                target_col = utils.baseline.TARGETS[target_key]["target"]
                scalar_features = feature_builder(target_key)
                params, score, trials, folds = choose_scalar_elasticnet(
                    outer_train_joint,
                    outer_test_year=test_year,
                    target_key=target_key,
                    model_name=model_name,
                    features=scalar_features,
                    countries=countries,
                )
                all_trials.extend(trials)
                all_inner_folds.extend(folds)
                started = time.perf_counter()
                predictions = fit_scalar_elasticnet(
                    outer_train_joint,
                    outer_test,
                    target_col=target_col,
                    features=scalar_features,
                    countries=countries,
                    params=params,
                )
                prediction_frames.append(
                    utils.prediction_frame(
                        outer_test,
                        target_key=target_key,
                        target_col=target_col,
                        model_name=model_name,
                        test_year=test_year,
                        y_pred=predictions,
                    )
                )
                selected_rows.append(
                    {
                        "model": model_name,
                        "target": target_key,
                        "test_year": test_year,
                        "seed": SELECTION_SEED,
                        "selected_hyperparameters": params_text(params),
                        "selected_mean_inner_target_rmse": score,
                        "target_scaling": False,
                        "target_scaler_statistics": "",
                        "outer_fit_runtime_seconds": time.perf_counter() - started,
                        "final_fit_convergence_warnings": 0,
                    }
                )

        params, score, trials, folds = choose_multitask_elasticnet(
            outer_train_joint,
            outer_test_year=test_year,
            features=features,
            countries=countries,
            model_name="MultiTaskElasticNet",
            scale_targets=False,
        )
        all_trials.extend(trials)
        all_inner_folds.extend(folds)
        started = time.perf_counter()
        predictions, fit_warnings = fit_joint(
            outer_train_joint,
            outer_test,
            features=features,
            countries=countries,
            estimator=multitask_estimator(params),
        )
        append_joint_predictions(
            prediction_frames,
            outer_test,
            test_year=test_year,
            model_name="MultiTaskElasticNet",
            predictions=predictions,
        )
        selected_rows.append(
            {
                "model": "MultiTaskElasticNet",
                "target": "joint",
                "test_year": test_year,
                "seed": SELECTION_SEED,
                "selected_hyperparameters": params_text(params),
                "selected_mean_inner_target_rmse": score,
                "target_scaling": False,
                "target_scaler_statistics": "",
                "outer_fit_runtime_seconds": time.perf_counter() - started,
                "final_fit_convergence_warnings": fit_warnings,
            }
        )

        params, score, trials, folds = choose_multitask_elasticnet(
            outer_train_joint,
            outer_test_year=test_year,
            features=features,
            countries=countries,
            model_name="ScaledTargetMultiTaskElasticNet",
            scale_targets=True,
        )
        all_trials.extend(trials)
        all_inner_folds.extend(folds)
        started = time.perf_counter()
        predictions, fit_warnings, target_stats = fit_target_scaled_joint(
            outer_train_joint,
            outer_test,
            features=features,
            countries=countries,
            estimator=multitask_estimator(params),
        )
        append_joint_predictions(
            prediction_frames,
            outer_test,
            test_year=test_year,
            model_name="ScaledTargetMultiTaskElasticNet",
            predictions=predictions,
        )
        selected_rows.append(
            {
                "model": "ScaledTargetMultiTaskElasticNet",
                "target": "joint",
                "test_year": test_year,
                "seed": SELECTION_SEED,
                "selected_hyperparameters": params_text(params),
                "selected_mean_inner_target_rmse": score,
                "target_scaling": True,
                "target_scaler_statistics": params_text(target_stats),
                "outer_fit_runtime_seconds": time.perf_counter() - started,
                "final_fit_convergence_warnings": fit_warnings,
            }
        )

        architecture, score, trials, folds = choose_joint_mlp(
            outer_train_joint,
            outer_test_year=test_year,
            features=features,
            countries=countries,
        )
        all_trials.extend(trials)
        all_inner_folds.extend(folds)
        for seed in MLP_SEEDS:
            started = time.perf_counter()
            predictions, fit_warnings = fit_joint(
                outer_train_joint,
                outer_test,
                features=features,
                countries=countries,
                estimator=mlp_estimator(architecture, seed),
            )
            append_joint_predictions(
                prediction_frames,
                outer_test,
                test_year=test_year,
                model_name=f"JointMLP_seed_{seed}",
                predictions=predictions,
            )
            selected_rows.append(
                {
                    "model": "JointMLP",
                    "target": "joint",
                    "test_year": test_year,
                    "seed": seed,
                    "selected_hyperparameters": architecture_text(architecture),
                    "selected_mean_inner_target_rmse": score,
                    "target_scaling": False,
                    "target_scaler_statistics": "",
                    "outer_fit_runtime_seconds": time.perf_counter() - started,
                    "final_fit_convergence_warnings": fit_warnings,
                }
            )

    predictions = pd.concat(prediction_frames, ignore_index=True)
    trials = pd.DataFrame(all_trials)
    inner_folds = pd.DataFrame(all_inner_folds)
    selected = pd.DataFrame(selected_rows)
    temporal = pd.DataFrame(temporal_rows)
    performance_frames = []
    fold_performance_frames = []
    integrity = []
    for target_key in TARGET_KEYS:
        target_predictions = predictions.loc[predictions["target"] == target_key].copy()
        integrity.append(
            utils.assert_prediction_integrity(
                target_predictions, f"multioutput predictions/{target_key}"
            )
        )
        performance_frames.append(utils.performance_table(target_predictions, target_key))
        fold_performance_frames.append(
            utils.performance_table(target_predictions, target_key, include_fold=True)
        )
    performance = pd.concat(performance_frames, ignore_index=True)
    fold_performance = pd.concat(fold_performance_frames, ignore_index=True)
    aggregate = (
        performance.groupby(["model", "scope"], as_index=False)
        .agg(
            mean_target_rmse=("rmse", "mean"),
            mean_target_r2=("r2", "mean"),
            mean_target_r2_os_vs_zero_change=("r2_os_vs_zero_change", "mean"),
            n_targets=("target", "nunique"),
        )
        .sort_values(["scope", "mean_target_rmse"])
    )
    decomposition = ablation_decomposition(performance)
    mlp_performance = performance.loc[
        performance["model"].str.startswith("JointMLP_seed_")
    ].copy()
    mlp_performance["seed"] = (
        mlp_performance["model"].str.rsplit("_", n=1).str[-1].astype(int)
    )
    stability = (
        mlp_performance.groupby(["target", "scope"], as_index=False)
        .agg(
            rmse_mean=("rmse", "mean"),
            rmse_std=("rmse", "std"),
            rmse_min=("rmse", "min"),
            rmse_max=("rmse", "max"),
        )
        .sort_values(["target", "scope"])
    )

    predictions.to_csv(utils.TABLE_DIR / "multioutput_predictions.csv", index=False)
    performance.to_csv(utils.TABLE_DIR / "multioutput_performance.csv", index=False)
    fold_performance.to_csv(
        utils.TABLE_DIR / "multioutput_performance_by_fold.csv", index=False
    )
    aggregate.to_csv(
        utils.TABLE_DIR / "multioutput_aggregated_performance.csv", index=False
    )
    decomposition.to_csv(
        utils.TABLE_DIR / "multioutput_ablation_decomposition.csv", index=False
    )
    stability.to_csv(
        utils.TABLE_DIR / "multioutput_mlp_seed_stability.csv", index=False
    )
    trials.to_csv(utils.TABLE_DIR / "multioutput_trials.csv", index=False)
    inner_folds.to_csv(
        utils.TABLE_DIR / "multioutput_inner_fold_results.csv", index=False
    )
    selected.to_csv(
        utils.TABLE_DIR / "multioutput_selected_hyperparameters.csv", index=False
    )
    temporal.to_csv(
        utils.TABLE_DIR / "multioutput_temporal_checks.csv", index=False
    )
    pd.DataFrame({"feature": features}).to_csv(
        utils.TABLE_DIR / "multioutput_feature_allowlist.csv", index=False
    )
    pd.DataFrame(allowlist_rows).to_csv(
        utils.TABLE_DIR / "multioutput_feature_allowlists.csv", index=False
    )
    write_audit(
        performance,
        aggregate,
        decomposition,
        stability,
        trials,
        inner_folds,
        selected,
        temporal,
        integrity,
    )
    print("Multi-output extension completed with native joint estimators.")


if __name__ == "__main__":
    main()
