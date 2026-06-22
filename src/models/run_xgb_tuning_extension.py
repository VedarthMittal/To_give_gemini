"""Compare frozen-grid, Optuna, and MARSopt XGBoost tuning chronologically."""

from __future__ import annotations

import importlib.metadata
import json
import time
from datetime import datetime, timezone
from typing import Any, Callable

import numpy as np
import optuna
import pandas as pd
from marsopt import Study as MarsStudy

import extension_utils as utils

SEARCH_BUDGET = 8
TUNING_SEED = 42
N_ESTIMATOR_CHOICES = [str(value) for value in range(80, 241, 20)]
MAX_DEPTH_CHOICES = [str(value) for value in range(2, 6)]


def typed_xgb_params(params: dict[str, Any]) -> dict[str, Any]:
    out = dict(params)
    out["n_estimators"] = int(out["n_estimators"])
    out["max_depth"] = int(out["max_depth"])
    return out


def search_params(trial: Any, optimizer: str) -> dict[str, Any]:
    if optimizer == "Optuna":
        return {
            "n_estimators": int(
                trial.suggest_categorical("n_estimators", N_ESTIMATOR_CHOICES)
            ),
            "max_depth": int(
                trial.suggest_categorical("max_depth", MAX_DEPTH_CHOICES)
            ),
            "learning_rate": trial.suggest_float(
                "learning_rate", 0.02, 0.10, log=True
            ),
            "subsample": trial.suggest_float("subsample", 0.70, 1.00),
            "colsample_bytree": trial.suggest_float(
                "colsample_bytree", 0.70, 1.00
            ),
            "reg_lambda": trial.suggest_float("reg_lambda", 1.0, 15.0, log=True),
            "min_child_weight": trial.suggest_float(
                "min_child_weight", 1.0, 5.0
            ),
        }
    if optimizer == "MARSopt":
        return {
            "n_estimators": int(
                trial.suggest_categorical("n_estimators", N_ESTIMATOR_CHOICES)
            ),
            "max_depth": int(
                trial.suggest_categorical("max_depth", MAX_DEPTH_CHOICES)
            ),
            "learning_rate": trial.suggest_float(
                "learning_rate", 0.02, 0.10, log=True
            ),
            "subsample": trial.suggest_float("subsample", 0.70, 1.00),
            "colsample_bytree": trial.suggest_float(
                "colsample_bytree", 0.70, 1.00
            ),
            "reg_lambda": trial.suggest_float("reg_lambda", 1.0, 15.0, log=True),
            "min_child_weight": trial.suggest_float(
                "min_child_weight", 1.0, 5.0
            ),
        }
    raise ValueError(f"Unsupported optimizer {optimizer}.")


def evaluate_params(
    params: dict[str, Any],
    *,
    outer_train: pd.DataFrame,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[float, list[dict[str, Any]]]:
    fold_rows: list[dict[str, Any]] = []
    scores: list[float] = []
    for validation_year, inner_train, inner_validation, temporal in utils.inner_year_splits(
        outer_train,
        outer_test_year=outer_test_year,
        target_cols=[target_col],
    ):
        started = time.perf_counter()
        predictions, _, _ = utils.baseline.fit_predict_xgboost(
            inner_train,
            inner_validation,
            target_col,
            features,
            params,
            countries,
        )
        score, scope, action_obs = utils.validation_rmse(
            inner_validation,
            inner_validation[target_col].to_numpy(dtype=float),
            predictions,
        )
        scores.append(score)
        fold_rows.append(
            {
                "validation_year": int(validation_year),
                "rmse": float(score),
                "scoring_scope": scope,
                "action_window_obs": action_obs,
                "fit_runtime_seconds": time.perf_counter() - started,
                "train_end": temporal["train_end"],
                "validation_start": temporal["evaluation_start"],
                "temporal_order_passed": temporal["passed"],
            }
        )
    return float(np.mean(scores)), fold_rows


def compact_grid_trials(
    *,
    outer_train: pd.DataFrame,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    trials = []
    folds = []
    for index, params in enumerate(utils.baseline.xgboost_candidates()):
        started = time.perf_counter()
        score, fold_rows = evaluate_params(
            params,
            outer_train=outer_train,
            outer_test_year=outer_test_year,
            target_key=target_key,
            target_col=target_col,
            features=features,
            countries=countries,
        )
        runtime = time.perf_counter() - started
        trials.append(
            {
                "trial_index": index,
                "mean_inner_rmse": score,
                "runtime_seconds": runtime,
                "params": params,
            }
        )
        for row in fold_rows:
            folds.append({"trial_index": index, **row})
    best = min(trials, key=lambda row: row["mean_inner_rmse"])
    return best["params"], trials, folds


def optuna_trials(
    *,
    outer_train: pd.DataFrame,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    sampler = optuna.samplers.TPESampler(
        seed=TUNING_SEED, n_startup_trials=min(4, SEARCH_BUDGET)
    )
    study = optuna.create_study(direction="minimize", sampler=sampler)

    def objective(trial: optuna.trial.Trial) -> float:
        params = search_params(trial, "Optuna")
        score, fold_rows = evaluate_params(
            params,
            outer_train=outer_train,
            outer_test_year=outer_test_year,
            target_key=target_key,
            target_col=target_col,
            features=features,
            countries=countries,
        )
        trial.set_user_attr("fold_rows", fold_rows)
        return score

    study.optimize(objective, n_trials=SEARCH_BUDGET, show_progress_bar=False)
    trials = []
    folds = []
    for trial in study.trials:
        trials.append(
            {
                "trial_index": int(trial.number),
                "mean_inner_rmse": float(trial.value),
                "runtime_seconds": trial.duration.total_seconds(),
                "params": typed_xgb_params(dict(trial.params)),
            }
        )
        for row in trial.user_attrs["fold_rows"]:
            folds.append({"trial_index": int(trial.number), **row})
    return typed_xgb_params(dict(study.best_params)), trials, folds


def marsopt_trials(
    *,
    outer_train: pd.DataFrame,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    study = MarsStudy(
        random_state=TUNING_SEED,
        n_init_points=min(4, SEARCH_BUDGET),
        verbose=False,
        direction="minimize",
    )

    def objective(trial: Any) -> float:
        params = search_params(trial, "MARSopt")
        score, fold_rows = evaluate_params(
            params,
            outer_train=outer_train,
            outer_test_year=outer_test_year,
            target_key=target_key,
            target_col=target_col,
            features=features,
            countries=countries,
        )
        trial.add_attr("fold_rows", fold_rows)
        return score

    study.optimize(objective, n_trials=SEARCH_BUDGET)
    trials = []
    folds = []
    for trial in study.trials:
        index = int(trial["iteration"]) - 1
        trials.append(
            {
                "trial_index": index,
                "mean_inner_rmse": float(trial["objective_value"]),
                "runtime_seconds": float(trial["trial_time"]),
                "params": typed_xgb_params(dict(trial["variables"])),
            }
        )
        for row in trial["user_attrs"]["fold_rows"]:
            folds.append({"trial_index": index, **row})
    return typed_xgb_params(dict(study.best_trial["variables"])), trials, folds


def run_optimizer(
    optimizer: str,
    runner: Callable[..., tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]],
    *,
    outer_train: pd.DataFrame,
    outer_test: pd.DataFrame,
    outer_test_year: int,
    target_key: str,
    target_col: str,
    features: list[str],
    countries: list[str],
) -> tuple[pd.DataFrame, list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    tuning_started = time.perf_counter()
    selected_params, trials, folds = runner(
        outer_train=outer_train,
        outer_test_year=outer_test_year,
        target_key=target_key,
        target_col=target_col,
        features=features,
        countries=countries,
    )
    tuning_runtime = time.perf_counter() - tuning_started
    selected_score = min(row["mean_inner_rmse"] for row in trials)
    selected_index = min(
        trials, key=lambda row: row["mean_inner_rmse"]
    )["trial_index"]
    for row in trials:
        row.update(
            {
                "target": target_key,
                "test_year": outer_test_year,
                "tuning_method": optimizer,
                "selected": row["trial_index"] == selected_index,
                "params_json": utils.json_text(row.pop("params")),
                "search_budget": len(trials),
                "seed": TUNING_SEED,
            }
        )
    for row in folds:
        row.update(
            {
                "target": target_key,
                "test_year": outer_test_year,
                "tuning_method": optimizer,
                "seed": TUNING_SEED,
            }
        )

    fit_started = time.perf_counter()
    y_pred, _, _ = utils.baseline.fit_predict_xgboost(
        outer_train,
        outer_test,
        target_col,
        features,
        selected_params,
        countries,
    )
    outer_fit_runtime = time.perf_counter() - fit_started
    predictions = utils.prediction_frame(
        outer_test,
        target_key=target_key,
        target_col=target_col,
        model_name=f"XGBoost_{optimizer}",
        test_year=outer_test_year,
        y_pred=y_pred,
    )
    selected = {
        "target": target_key,
        "test_year": outer_test_year,
        "tuning_method": optimizer,
        "selected_params_json": utils.json_text(selected_params),
        "selected_trial_index": selected_index,
        "selected_mean_inner_rmse": selected_score,
        "search_budget": len(trials),
        "seed": TUNING_SEED,
        "tuning_runtime_seconds": tuning_runtime,
        "outer_fit_runtime_seconds": outer_fit_runtime,
    }
    return predictions, trials, folds, selected


def write_audit(
    performance: pd.DataFrame,
    trials: pd.DataFrame,
    folds: pd.DataFrame,
    selected: pd.DataFrame,
    temporal: pd.DataFrame,
    integrity: list[dict[str, Any]],
) -> None:
    primary = (
        performance.loc[performance["scope"] == "action_window"]
        .sort_values(["target", "rmse"])
        .reset_index(drop=True)
    )
    secondary = (
        performance.loc[performance["scope"] == "all_months"]
        .sort_values(["target", "rmse"])
        .reset_index(drop=True)
    )
    fallback_count = int((folds["scoring_scope"] == "all_months_fallback").sum())
    lines = [
        "# XGBoost Tuning Extension Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Design",
        "",
        "This extension compares the frozen compact XGBoost grid with Optuna and "
        "MARSopt. Each optimizer sees only the three chronological inner-validation "
        "years for a given outer fold. Outer-test predictions are created only "
        "after parameter selection.",
        "",
        f"Optuna and MARSopt each receive an equal budget of `{SEARCH_BUDGET}` "
        "trials per target and outer fold, with seed `42` and the same search "
        "space. The compact grid has its historical three candidates and is a "
        "reference, not an equal-budget optimizer comparison.",
        "",
        "MARSopt installed from the documented Python package and passed a small "
        "reproducible probe before this run. Public documentation confirms the "
        "package exists. Whether it was designed by the thesis supervisor remains "
        "a point for supervisor confirmation and is not claimed here.",
        "",
        "## Temporal Checks",
        "",
        utils.baseline.df_to_markdown(temporal),
        "",
        f"All outer checks passed: `{bool(temporal['passed'].all())}`. Inner-fold "
        f"checks passed: `{bool(folds['temporal_order_passed'].all())}`. "
        f"Inner folds using the documented all-month fallback because they had "
        f"too few action-window observations: `{fallback_count}`.",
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
        "## Runtime Summary",
        "",
        utils.baseline.df_to_markdown(
            selected.groupby(["target", "tuning_method"], as_index=False)
            .agg(
                tuning_runtime_seconds=("tuning_runtime_seconds", "sum"),
                outer_fit_runtime_seconds=("outer_fit_runtime_seconds", "sum"),
            )
            .round(3)
        ),
        "",
        "## Limitations",
        "",
        "The eight-trial budget is intentionally restrained and suitable for a "
        "robustness extension, not for claiming that one optimizer is universally "
        "better. Results should be reported with the frozen scalar baseline and "
        "full trial tables available in the appendix.",
        "",
        f"Recorded trial rows: `{len(trials)}`. Recorded inner-fold rows: "
        f"`{len(folds)}`.",
        "",
        "## Official Documentation",
        "",
        "- Optuna `create_study`: "
        "https://optuna.readthedocs.io/en/stable/reference/generated/"
        "optuna.create_study.html",
        "- MARSopt getting started: "
        "https://marsopt.readthedocs.io/en/latest/getting_started.html",
        "",
    ]
    (utils.REPORT_DIR / "xgb_tuning_audit.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    panel = utils.load_panel()
    countries = utils.countries_from(panel)
    prediction_frames = []
    all_trials: list[dict[str, Any]] = []
    all_folds: list[dict[str, Any]] = []
    selected_rows: list[dict[str, Any]] = []
    temporal_rows: list[dict[str, Any]] = []
    runners = {
        "CompactGrid": compact_grid_trials,
        "Optuna": optuna_trials,
        "MARSopt": marsopt_trials,
    }

    for target_key in ["nfc", "hh"]:
        target_col = utils.baseline.TARGETS[target_key]["target"]
        features = utils.baseline.base_features_for_target(target_key)
        for test_year in utils.OUTER_TEST_YEARS:
            outer_train = panel.loc[panel["year"] < test_year].copy()
            outer_test = panel.loc[
                (panel["year"] == test_year) & panel[target_col].notna()
            ].copy()
            temporal_rows.append(
                utils.assert_temporal_order(
                    outer_train,
                    outer_test,
                    split_name=f"xgb_{target_key}_outer_{test_year}",
                )
            )
            for optimizer, runner in runners.items():
                predictions, trials, folds, selected = run_optimizer(
                    optimizer,
                    runner,
                    outer_train=outer_train,
                    outer_test=outer_test,
                    outer_test_year=test_year,
                    target_key=target_key,
                    target_col=target_col,
                    features=features,
                    countries=countries,
                )
                prediction_frames.append(predictions)
                all_trials.extend(trials)
                all_folds.extend(folds)
                selected_rows.append(selected)

    predictions = pd.concat(prediction_frames, ignore_index=True)
    trials = pd.DataFrame(all_trials)
    folds = pd.DataFrame(all_folds)
    selected = pd.DataFrame(selected_rows)
    temporal = pd.DataFrame(temporal_rows)
    integrity = []
    for target_key in ["nfc", "hh"]:
        target_predictions = predictions.loc[predictions["target"] == target_key].copy()
        integrity.append(
            utils.assert_prediction_integrity(
                target_predictions, f"xgb tuning predictions/{target_key}"
            )
        )

    predictions.to_csv(utils.TABLE_DIR / "xgb_tuning_predictions.csv", index=False)
    trials.to_csv(utils.TABLE_DIR / "xgb_tuning_trials.csv", index=False)
    folds.to_csv(utils.TABLE_DIR / "xgb_tuning_inner_fold_results.csv", index=False)
    selected.to_csv(
        utils.TABLE_DIR / "xgb_tuning_selected_hyperparameters.csv", index=False
    )
    temporal.to_csv(utils.TABLE_DIR / "xgb_tuning_temporal_checks.csv", index=False)
    performance = pd.concat(
        [
            utils.performance_table(
                predictions.loc[predictions["target"] == target_key].copy(),
                target_key,
            )
            for target_key in ["nfc", "hh"]
        ],
        ignore_index=True,
    )
    fold_performance = pd.concat(
        [
            utils.performance_table(
                predictions.loc[predictions["target"] == target_key].copy(),
                target_key,
                include_fold=True,
            )
            for target_key in ["nfc", "hh"]
        ],
        ignore_index=True,
    )
    performance.to_csv(utils.TABLE_DIR / "xgb_tuning_performance.csv", index=False)
    fold_performance.to_csv(
        utils.TABLE_DIR / "xgb_tuning_performance_by_fold.csv", index=False
    )
    write_audit(performance, trials, folds, selected, temporal, integrity)
    versions = {
        "optuna": importlib.metadata.version("optuna"),
        "marsopt": importlib.metadata.version("marsopt"),
    }
    print(f"XGBoost tuning extension completed: {json.dumps(versions)}")


if __name__ == "__main__":
    main()
