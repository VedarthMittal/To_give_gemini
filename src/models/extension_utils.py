"""Shared helpers for thesis modeling extensions.

The frozen scalar pipeline remains the source of truth for panel engineering,
feature allowlists, and date conventions. Extension scripts import and reuse it
without changing its historical outputs.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

MODEL_DIR = Path(__file__).resolve().parent
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

import run_modeling_pipeline as baseline

PROJECT_ROOT = baseline.PROJECT_ROOT
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
MANAGEMENT_DIR = PROJECT_ROOT / "docs" / "management"
RANDOM_STATE = baseline.RANDOM_STATE
OUTER_TEST_YEARS = baseline.OUTER_TEST_YEARS
ROW_KEYS = ["target", "country", "date", "test_year", "is_action_window"]


def ensure_output_dirs() -> None:
    for directory in [TABLE_DIR, FIGURE_DIR, REPORT_DIR, MANAGEMENT_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def load_panel() -> pd.DataFrame:
    return baseline.load_and_engineer_panel()


def countries_from(panel: pd.DataFrame) -> list[str]:
    return sorted(panel["country"].dropna().astype(str).unique().tolist())


def multioutput_features() -> list[str]:
    """Explicit shared allowlist for the genuinely joint two-target models."""
    return list(
        dict.fromkeys(
            baseline.POLICY_LAG_FEATURES
            + baseline.MARKET_FEATURES
            + [
                baseline.TARGETS["nfc"]["level_lag"],
                baseline.TARGETS["nfc"]["target_lag"],
                baseline.TARGETS["hh"]["level_lag"],
                baseline.TARGETS["hh"]["target_lag"],
            ]
            + baseline.CONTROL_FEATURES
        )
    )


def rmse(y_true: Iterable[float], y_pred: Iterable[float]) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def r2_os(
    y_true: Iterable[float],
    y_pred: Iterable[float],
    benchmark_pred: Iterable[float],
) -> float:
    model_mse = float(mean_squared_error(y_true, y_pred))
    benchmark_mse = float(mean_squared_error(y_true, benchmark_pred))
    return float(1.0 - model_mse / benchmark_mse) if benchmark_mse > 0 else math.nan


def frozen_predictions(target_key: str) -> pd.DataFrame:
    path = TABLE_DIR / f"model_predictions_{target_key}.csv"
    frame = pd.read_csv(path, parse_dates=["date"])
    return frame


def attach_frozen_benchmarks(
    predictions: pd.DataFrame, target_key: str
) -> pd.DataFrame:
    frozen = frozen_predictions(target_key)
    frozen = frozen.loc[
        frozen["model"].isin(["ZeroChange", "PolicyLagFE_OLS"]),
        ROW_KEYS + ["model", "y_true", "y_pred"],
    ].copy()
    benchmark = frozen.pivot(
        index=ROW_KEYS, columns="model", values=["y_true", "y_pred"]
    ).reset_index()
    benchmark.columns = [
        "_".join(part for part in column if part).rstrip("_")
        if isinstance(column, tuple)
        else column
        for column in benchmark.columns
    ]
    benchmark = benchmark.rename(
        columns={
            "y_pred_ZeroChange": "benchmark_zero_pred",
            "y_pred_PolicyLagFE_OLS": "benchmark_policy_ols_pred",
            "y_true_ZeroChange": "frozen_y_true",
        }
    )
    benchmark = benchmark.drop(columns=["y_true_PolicyLagFE_OLS"], errors="ignore")

    out = predictions.copy()
    out["date"] = pd.to_datetime(out["date"])
    out = out.merge(benchmark, on=ROW_KEYS, how="left", validate="many_to_one")
    if out[["benchmark_zero_pred", "benchmark_policy_ols_pred", "frozen_y_true"]].isna().any().any():
        raise ValueError(f"Missing frozen benchmark rows while attaching {target_key}.")
    if not np.allclose(out["y_true"], out["frozen_y_true"], equal_nan=True):
        raise ValueError(f"Target values differ from frozen benchmark rows for {target_key}.")
    return out


def performance_table(
    predictions: pd.DataFrame,
    target_key: str,
    *,
    include_fold: bool = False,
) -> pd.DataFrame:
    enriched = attach_frozen_benchmarks(predictions, target_key)
    groups = ["model", "test_year"] if include_fold else ["model"]
    rows: list[dict[str, Any]] = []

    for group_key, model_frame in enriched.groupby(groups, sort=True):
        if include_fold:
            model, test_year = group_key
        else:
            model = group_key[0] if isinstance(group_key, tuple) else group_key
            test_year = None
        for scope, scope_mask in [
            ("action_window", model_frame["is_action_window"].astype(int) == 1),
            ("all_months", pd.Series(True, index=model_frame.index)),
        ]:
            frame = model_frame.loc[scope_mask].copy()
            y_true = frame["y_true"].to_numpy(dtype=float)
            y_pred = frame["y_pred"].to_numpy(dtype=float)
            if len(frame) == 0:
                row = {
                    "target": target_key,
                    "model": model,
                    "scope": scope,
                    "rmse": math.nan,
                    "r2": math.nan,
                    "r2_os_vs_zero_change": math.nan,
                    "r2_os_vs_policy_lag_fe_ols": math.nan,
                    "n_obs": 0,
                }
                if include_fold:
                    row["test_year"] = int(test_year)
                rows.append(row)
                continue
            row: dict[str, Any] = {
                "target": target_key,
                "model": model,
                "scope": scope,
                "rmse": rmse(y_true, y_pred),
                "r2": float(r2_score(y_true, y_pred)) if len(frame) >= 2 else math.nan,
                "r2_os_vs_zero_change": r2_os(
                    y_true, y_pred, frame["benchmark_zero_pred"]
                ),
                "r2_os_vs_policy_lag_fe_ols": r2_os(
                    y_true, y_pred, frame["benchmark_policy_ols_pred"]
                ),
                "n_obs": int(len(frame)),
            }
            if include_fold:
                row["test_year"] = int(test_year)
            rows.append(row)

    columns = [
        "target",
        "model",
        "scope",
        "rmse",
        "r2",
        "r2_os_vs_zero_change",
        "r2_os_vs_policy_lag_fe_ols",
        "n_obs",
    ]
    if include_fold:
        columns.insert(2, "test_year")
    return pd.DataFrame(rows).loc[:, columns]


def assert_prediction_integrity(predictions: pd.DataFrame, label: str) -> dict[str, Any]:
    required = ROW_KEYS + ["model", "y_true", "y_pred"]
    missing_columns = sorted(set(required) - set(predictions.columns))
    if missing_columns:
        raise ValueError(f"{label}: missing prediction columns {missing_columns}.")
    if predictions[required].isna().any().any():
        raise ValueError(f"{label}: predictions contain missing required values.")
    if not np.isfinite(predictions[["y_true", "y_pred"]].to_numpy(dtype=float)).all():
        raise ValueError(f"{label}: predictions contain non-finite numeric values.")
    duplicate_keys = int(predictions.duplicated(ROW_KEYS + ["model"]).sum())
    if duplicate_keys:
        raise ValueError(f"{label}: found {duplicate_keys} duplicate prediction rows.")
    return {
        "label": label,
        "rows": int(len(predictions)),
        "models": int(predictions["model"].nunique()),
        "missing_required_values": 0,
        "non_finite_target_or_prediction": 0,
        "duplicate_model_rows": 0,
    }


def assert_temporal_order(
    train: pd.DataFrame,
    evaluation: pd.DataFrame,
    *,
    split_name: str,
) -> dict[str, Any]:
    if train.empty or evaluation.empty:
        raise ValueError(f"{split_name}: empty training or evaluation frame.")
    train_max = pd.to_datetime(train["date"]).max()
    eval_min = pd.to_datetime(evaluation["date"]).min()
    if not train_max < eval_min:
        raise ValueError(
            f"{split_name}: leakage risk because training ends {train_max} "
            f"and evaluation starts {eval_min}."
        )
    return {
        "split": split_name,
        "train_rows": int(len(train)),
        "evaluation_rows": int(len(evaluation)),
        "train_end": train_max.date().isoformat(),
        "evaluation_start": eval_min.date().isoformat(),
        "passed": True,
    }


def inner_year_splits(
    outer_train: pd.DataFrame,
    *,
    outer_test_year: int,
    target_cols: list[str],
) -> list[tuple[int, pd.DataFrame, pd.DataFrame, dict[str, Any]]]:
    splits = []
    for validation_year in [
        outer_test_year - 3,
        outer_test_year - 2,
        outer_test_year - 1,
    ]:
        inner_train = outer_train.loc[
            (outer_train["year"] < validation_year)
            & outer_train[target_cols].notna().all(axis=1)
        ].copy()
        inner_validation = outer_train.loc[
            (outer_train["year"] == validation_year)
            & outer_train[target_cols].notna().all(axis=1)
        ].copy()
        audit = assert_temporal_order(
            inner_train,
            inner_validation,
            split_name=f"outer_{outer_test_year}_inner_{validation_year}",
        )
        splits.append((validation_year, inner_train, inner_validation, audit))
    return splits


def validation_rmse(
    validation: pd.DataFrame,
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> tuple[float, str, int]:
    action_mask = validation["is_action_window"].astype(int).to_numpy() == 1
    action_obs = int(action_mask.sum())
    if action_obs >= baseline.MIN_ACTION_VALIDATION_OBS:
        return rmse(y_true[action_mask], y_pred[action_mask]), "action_window", action_obs
    return rmse(y_true, y_pred), "all_months_fallback", action_obs


def build_scaled_pipeline(
    features: list[str],
    estimator: Any,
    countries: list[str],
) -> Pipeline:
    _, numeric_features = baseline.add_linear_missing_indicators(
        pd.DataFrame(columns=features + ["country"]), features
    )
    return baseline.build_linear_pipeline(
        numeric_features,
        estimator,
        scale_numeric=True,
        countries=countries,
    )


def fit_scaled_model(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_cols: list[str],
    features: list[str],
    estimator: Any,
    countries: list[str],
) -> tuple[np.ndarray, Pipeline]:
    train_fit = train.loc[train[target_cols].notna().all(axis=1)].copy()
    if train_fit.empty:
        raise ValueError(f"No training rows with all targets {target_cols}.")
    x_train, numeric_features = baseline.add_linear_missing_indicators(
        train_fit, features
    )
    x_test, _ = baseline.add_linear_missing_indicators(test, features)
    model = baseline.build_linear_pipeline(
        numeric_features,
        estimator,
        scale_numeric=True,
        countries=countries,
    )
    y_train = train_fit[target_cols]
    if len(target_cols) == 1:
        y_train = y_train.iloc[:, 0]
    model.fit(x_train, y_train)
    return np.asarray(model.predict(x_test)), model


def fit_scaled_model_with_target_scaling(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_cols: list[str],
    features: list[str],
    estimator: Any,
    countries: list[str],
) -> tuple[np.ndarray, Pipeline, dict[str, list[float]]]:
    """Fit X preprocessing and target standardization on training rows only."""
    train_fit = train.loc[train[target_cols].notna().all(axis=1)].copy()
    if train_fit.empty:
        raise ValueError(f"No training rows with all targets {target_cols}.")
    x_train, numeric_features = baseline.add_linear_missing_indicators(
        train_fit, features
    )
    x_test, _ = baseline.add_linear_missing_indicators(test, features)
    model = baseline.build_linear_pipeline(
        numeric_features,
        estimator,
        scale_numeric=True,
        countries=countries,
    )
    y_train = train_fit[target_cols].to_numpy(dtype=float)
    means = y_train.mean(axis=0)
    scales = y_train.std(axis=0, ddof=0)
    scales = np.where(scales > 0, scales, 1.0)
    model.fit(x_train, (y_train - means) / scales)
    scaled_predictions = np.asarray(model.predict(x_test))
    predictions = scaled_predictions * scales + means
    return predictions, model, {
        "target_means": means.tolist(),
        "target_scales": scales.tolist(),
    }


def prediction_frame(
    test: pd.DataFrame,
    *,
    target_key: str,
    target_col: str,
    model_name: str,
    test_year: int,
    y_pred: Iterable[float],
) -> pd.DataFrame:
    out = test.loc[
        :, ["country", "date", "is_action_window", target_col]
    ].copy()
    out = out.rename(columns={target_col: "y_true"})
    out["target"] = target_key
    out["model"] = model_name
    out["test_year"] = int(test_year)
    out["y_pred"] = np.asarray(y_pred)
    return out.loc[
        :,
        [
            "target",
            "model",
            "country",
            "date",
            "test_year",
            "is_action_window",
            "y_true",
            "y_pred",
        ],
    ]


def selected_baseline_params(
    target_key: str, model_name: str, test_year: int
) -> dict[str, Any]:
    table = pd.read_csv(TABLE_DIR / "model_hyperparameters.csv")
    row = table.loc[
        (table["target"] == target_key)
        & (table["model"] == model_name)
        & (table["test_year"] == test_year)
    ]
    if len(row) != 1:
        raise ValueError(
            f"Expected one frozen parameter row for {target_key}/{model_name}/{test_year}."
        )
    return json.loads(row.iloc[0]["selected_hyperparameters"])


def json_text(value: Any) -> str:
    return json.dumps(value, sort_keys=True)
