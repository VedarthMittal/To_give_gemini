"""Final thesis modeling pipeline.

This script implements the modeling contract in
docs/management/methodology_execution_plan.md. It deliberately does not read
or reuse the old exploratory RMSE outputs.
"""

from __future__ import annotations

import itertools
import json
import math
import warnings
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    from interpret.glassbox import ExplainableBoostingRegressor
except ImportError as exc:  # pragma: no cover - handled at runtime
    ExplainableBoostingRegressor = None
    EBM_IMPORT_ERROR = exc
else:
    EBM_IMPORT_ERROR = None

try:
    import lightgbm as lgb
except ImportError as exc:  # pragma: no cover - handled at runtime
    lgb = None
    LGB_IMPORT_ERROR = exc
else:
    LGB_IMPORT_ERROR = None

try:
    import shap
except ImportError as exc:  # pragma: no cover - handled at runtime
    shap = None
    SHAP_IMPORT_ERROR = exc
else:
    SHAP_IMPORT_ERROR = None

try:
    import xgboost as xgb
except ImportError as exc:  # pragma: no cover - handled at runtime
    xgb = None
    XGB_IMPORT_ERROR = exc
else:
    XGB_IMPORT_ERROR = None


warnings.filterwarnings("ignore", message="Missing values detected.*")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "panel.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"

RANDOM_STATE = 42
OUTER_TEST_YEARS = list(range(2013, 2026))
MIN_ACTION_VALIDATION_OBS = 19

MODEL_ORDER = [
    "ZeroChange",
    "PolicyLagFE_OLS",
    "ECM_policy",
    "ECM_euribor",
    "ElasticNet",
    "EBM",
    "XGBoost",
    "LightGBM",
]

TARGETS = {
    "nfc": {
        "target": "dlending_rate_nfc",
        "level": "lending_rate_nfc",
        "level_lag": "lending_rate_nfc_lag1",
        "target_lag": "dlending_rate_nfc_lag1",
        "label": "NFC",
    },
    "hh": {
        "target": "dlending_rate_hh",
        "level": "lending_rate_hh",
        "level_lag": "lending_rate_hh_lag1",
        "target_lag": "dlending_rate_hh_lag1",
        "label": "Household",
    },
}

POLICY_LAG_FEATURES = [
    "dpolicy_rate",
    "dpolicy_rate_lag1",
    "dpolicy_rate_lag2",
    "dpolicy_rate_lag3",
]

CONTROL_FEATURES = [
    "hicp_yoy_lag1",
    "unemployment_lag1",
    "gdp_growth",
    "log_loan_to_gdp_lag1",
    "sovereign_spread_lag1",
    "hhi",
    "hhi_imputed",
    "npl_ratio",
    "npl_stale",
    "capital_ratio",
    "capital_stale",
    "is_zlb_era",
]

MARKET_FEATURES = [
    "policy_rate_lag1",
    "euribor_3m_lag1",
    "euribor_vol_lag1",
]

INTERACTION_MODERATORS = [
    "is_zlb_era",
    "sovereign_spread_lag1",
    "npl_ratio",
    "capital_ratio",
    "hhi",
]


@dataclass
class AuditLog:
    warnings: list[str] = field(default_factory=list)
    validation_fallbacks: list[dict[str, Any]] = field(default_factory=list)
    fold_records: list[dict[str, Any]] = field(default_factory=list)
    ecm_diagnostics: list[dict[str, Any]] = field(default_factory=list)
    tuning_records: list[dict[str, Any]] = field(default_factory=list)


def make_one_hot_encoder(
    *, drop: str | None, categories: list[list[str]] | str = "auto"
) -> OneHotEncoder:
    try:
        return OneHotEncoder(
            categories=categories,
            drop=drop,
            handle_unknown="ignore",
            sparse_output=False,
        )
    except TypeError:  # sklearn < 1.2
        return OneHotEncoder(
            categories=categories,
            drop=drop,
            handle_unknown="ignore",
            sparse=False,
        )


def make_imputer() -> SimpleImputer:
    try:
        return SimpleImputer(strategy="median", keep_empty_features=True)
    except TypeError:  # sklearn < 1.2
        return SimpleImputer(strategy="median")


def rmse(y_true: pd.Series | np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def df_to_markdown(
    frame: pd.DataFrame, *, index: bool = False, max_rows: int | None = None
) -> str:
    if frame.empty:
        return "_No rows._"

    display = frame.copy()
    if max_rows is not None and len(display) > max_rows:
        display = display.head(max_rows).copy()

    if index:
        display = display.reset_index()
    else:
        display = display.reset_index(drop=True)

    display = display.astype(object).where(pd.notna(display), "")
    columns = [str(column) for column in display.columns]
    data_rows = [
        [str(value) for value in row]
        for row in display.itertuples(index=False, name=None)
    ]

    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in data_rows)
    if max_rows is not None and len(frame) > max_rows:
        lines.append(
            f"\n_Showing first {max_rows} of {len(frame)} rows._"
        )
    return "\n".join(lines)


def feature_missing_indicator_name(feature: str) -> str:
    return f"{feature}_missing"


def country_dummy_names(countries: list[str], *, drop_first: bool) -> list[str]:
    source = countries[1:] if drop_first else countries
    return [f"country_{country}" for country in source]


def linear_feature_names(
    base_features: list[str], countries: list[str], *, drop_first_country: bool = True
) -> list[str]:
    indicators = [feature_missing_indicator_name(feature) for feature in base_features]
    return base_features + indicators + country_dummy_names(
        countries, drop_first=drop_first_country
    )


def add_linear_missing_indicators(
    frame: pd.DataFrame, base_features: list[str]
) -> tuple[pd.DataFrame, list[str]]:
    columns = base_features + ["country"]
    x = frame.loc[:, columns].copy()
    indicator_columns: list[str] = []

    for feature in base_features:
        indicator = feature_missing_indicator_name(feature)
        x[indicator] = x[feature].isna().astype(int)
        indicator_columns.append(indicator)

    return x, base_features + indicator_columns


def build_linear_pipeline(
    numeric_features: list[str],
    estimator: Any,
    *,
    scale_numeric: bool,
    countries: list[str],
) -> Pipeline:
    numeric_steps: list[tuple[str, Any]] = [("imputer", make_imputer())]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", Pipeline(numeric_steps), numeric_features),
            (
                "country",
                make_one_hot_encoder(drop="first", categories=[countries]),
                ["country"],
            ),
        ],
        remainder="drop",
    )

    return Pipeline(
        steps=[
            ("preprocess", preprocessor),
            ("model", estimator),
        ]
    )


def load_and_engineer_panel() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    df = df.sort_values(["country", "date"]).reset_index(drop=True)

    for flag in ["hhi_imputed", "npl_stale", "capital_stale"]:
        df[flag] = df[flag].astype(int)

    grouped = df.groupby("country", group_keys=False)

    for lag in [1, 2, 3]:
        df[f"dpolicy_rate_lag{lag}"] = grouped["dpolicy_rate"].shift(lag)

    lag_one_columns = [
        "policy_rate",
        "euribor_3m",
        "euribor_vol",
        "hicp_yoy",
        "unemployment",
        "log_loan_to_gdp",
        "sovereign_spread",
    ]
    for column in lag_one_columns:
        df[f"{column}_lag1"] = grouped[column].shift(1)

    for target_config in TARGETS.values():
        df[target_config["level_lag"]] = grouped[target_config["level"]].shift(1)
        df[target_config["target_lag"]] = grouped[target_config["target"]].shift(1)

    for policy_feature, moderator in itertools.product(
        POLICY_LAG_FEATURES, INTERACTION_MODERATORS
    ):
        df[f"{policy_feature}_x_{moderator}"] = (
            df[policy_feature] * df[moderator]
        )

    df["year"] = df["date"].dt.year
    return df


def base_features_for_target(target_key: str) -> list[str]:
    config = TARGETS[target_key]
    return (
        POLICY_LAG_FEATURES
        + MARKET_FEATURES
        + [config["level_lag"], config["target_lag"]]
        + CONTROL_FEATURES
    )


def elasticnet_features_for_target(target_key: str) -> list[str]:
    interactions = [
        f"{policy_feature}_x_{moderator}"
        for policy_feature, moderator in itertools.product(
            POLICY_LAG_FEATURES, INTERACTION_MODERATORS
        )
    ]
    return base_features_for_target(target_key) + interactions


def ecm_features(ref_rate: str) -> list[str]:
    ect_feature = f"ECT_{ref_rate}_lag1"
    return (
        POLICY_LAG_FEATURES
        + [ect_feature]
        + CONTROL_FEATURES
        + ["euribor_3m_lag1", "euribor_vol_lag1"]
    )


def policy_ols_features() -> list[str]:
    return POLICY_LAG_FEATURES.copy()


def tree_matrix(
    frame: pd.DataFrame, numeric_features: list[str], countries: list[str]
) -> pd.DataFrame:
    x_numeric = frame.loc[:, numeric_features].copy()
    for column in x_numeric.columns:
        if x_numeric[column].dtype == bool:
            x_numeric[column] = x_numeric[column].astype(int)

    dummies = pd.get_dummies(frame["country"], prefix="country", dtype=int)
    expected_dummies = country_dummy_names(countries, drop_first=False)
    for column in expected_dummies:
        if column not in dummies.columns:
            dummies[column] = 0

    dummies = dummies.loc[:, expected_dummies]
    x = pd.concat(
        [
            x_numeric.reset_index(drop=True),
            dummies.reset_index(drop=True),
        ],
        axis=1,
    )
    return x


def fit_predict_linear(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    base_features: list[str],
    estimator: Any,
    *,
    scale_numeric: bool,
    countries: list[str],
) -> tuple[np.ndarray, Pipeline]:
    train_fit = train.loc[train[target_col].notna()].copy()
    if train_fit.empty:
        raise ValueError(f"No training rows with non-missing target {target_col}.")

    x_train, numeric_features = add_linear_missing_indicators(
        train_fit, base_features
    )
    x_test, _ = add_linear_missing_indicators(test, base_features)

    model = build_linear_pipeline(
        numeric_features,
        estimator,
        scale_numeric=scale_numeric,
        countries=countries,
    )
    model.fit(x_train, train_fit[target_col])
    predictions = model.predict(x_test)
    return np.asarray(predictions), model


def fit_predict_policy_ols(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    countries: list[str],
) -> tuple[np.ndarray, Pipeline]:
    return fit_predict_linear(
        train,
        test,
        target_col,
        policy_ols_features(),
        LinearRegression(),
        scale_numeric=False,
        countries=countries,
    )


def long_run_design(
    frame: pd.DataFrame, ref_rate: str, countries: list[str]
) -> pd.DataFrame:
    design = pd.DataFrame(index=frame.index)
    design["const"] = 1.0
    design[ref_rate] = frame[ref_rate].astype(float)

    dummies = pd.get_dummies(frame["country"], prefix="country", dtype=float)
    expected = country_dummy_names(countries, drop_first=True)
    for column in expected:
        if column not in dummies.columns:
            dummies[column] = 0.0
    design = pd.concat([design, dummies.loc[:, expected]], axis=1)
    return design.astype(float)


def fit_long_run_ect(
    train: pd.DataFrame,
    fold_frame: pd.DataFrame,
    *,
    target_key: str,
    ref_rate: str,
    countries: list[str],
) -> tuple[pd.Series, dict[str, Any]]:
    level_col = TARGETS[target_key]["level"]
    long_train = train.loc[train[level_col].notna() & train[ref_rate].notna()].copy()
    if long_train.empty:
        raise ValueError(
            f"No long-run training rows for {target_key} with reference {ref_rate}."
        )

    x_train = long_run_design(long_train, ref_rate, countries)
    y_train = long_train[level_col].astype(float).to_numpy()
    beta, *_ = np.linalg.lstsq(x_train.to_numpy(), y_train, rcond=None)
    params = pd.Series(beta, index=x_train.columns)

    ect = pd.Series(np.nan, index=fold_frame.index, dtype=float)
    usable = fold_frame[level_col].notna() & fold_frame[ref_rate].notna()
    if usable.any():
        x_fold = long_run_design(fold_frame.loc[usable], ref_rate, countries)
        fitted = x_fold.to_numpy() @ params.reindex(x_fold.columns).to_numpy()
        ect.loc[usable] = fold_frame.loc[usable, level_col].astype(float) - fitted

    diagnostics = {
        "target": target_key,
        "ref_rate": ref_rate,
        "n_long_run_train": int(len(long_train)),
        "long_run_beta": float(params[ref_rate]),
        "long_run_intercept": float(params["const"]),
        "long_run_train_start": long_train["date"].min().date().isoformat(),
        "long_run_train_end": long_train["date"].max().date().isoformat(),
    }
    return ect, diagnostics


def fit_predict_ecm(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_key: str,
    ref_rate: str,
    countries: list[str],
    audit: AuditLog,
    *,
    test_year: int,
) -> tuple[np.ndarray, Pipeline, dict[str, Any]]:
    target_col = TARGETS[target_key]["target"]
    fold_frame = (
        pd.concat([train, test], axis=0)
        .sort_values(["country", "date"])
        .copy()
    )
    ect, diagnostics = fit_long_run_ect(
        train,
        fold_frame,
        target_key=target_key,
        ref_rate=ref_rate,
        countries=countries,
    )

    ect_col = f"ECT_{ref_rate}"
    ect_lag_col = f"{ect_col}_lag1"
    fold_frame[ect_col] = ect
    fold_frame[ect_lag_col] = fold_frame.groupby("country")[ect_col].shift(1)

    train_ecm = fold_frame.loc[fold_frame["year"] < test_year].copy()
    test_ecm = fold_frame.loc[
        (fold_frame["year"] == test_year) & fold_frame[target_col].notna()
    ].copy()

    features = ecm_features(ref_rate)
    predictions, model = fit_predict_linear(
        train_ecm,
        test_ecm,
        target_col,
        features,
        LinearRegression(),
        scale_numeric=False,
        countries=countries,
    )

    diagnostics.update(
        {
            "test_year": test_year,
            "short_run_train_rows": int(train_ecm[target_col].notna().sum()),
            "short_run_test_rows": int(len(test_ecm)),
        }
    )
    audit.ecm_diagnostics.append(diagnostics)
    return predictions, model, diagnostics


def elasticnet_candidates() -> list[dict[str, Any]]:
    return [
        {"alpha": alpha, "l1_ratio": l1_ratio}
        for alpha, l1_ratio in itertools.product(
            [0.001, 0.01, 0.1], [0.2, 0.8]
        )
    ]


def xgboost_candidates() -> list[dict[str, Any]]:
    return [
        {
            "n_estimators": 120,
            "max_depth": 2,
            "learning_rate": 0.04,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "reg_lambda": 5.0,
            "min_child_weight": 1.0,
        },
        {
            "n_estimators": 180,
            "max_depth": 3,
            "learning_rate": 0.03,
            "subsample": 0.9,
            "colsample_bytree": 0.9,
            "reg_lambda": 10.0,
            "min_child_weight": 2.0,
        },
        {
            "n_estimators": 120,
            "max_depth": 4,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "reg_lambda": 1.0,
            "min_child_weight": 3.0,
        },
    ]


def lightgbm_candidates() -> list[dict[str, Any]]:
    return [
        {
            "n_estimators": 120,
            "num_leaves": 7,
            "max_depth": 3,
            "learning_rate": 0.04,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "reg_lambda": 5.0,
            "min_child_samples": 12,
        },
        {
            "n_estimators": 180,
            "num_leaves": 15,
            "max_depth": 4,
            "learning_rate": 0.03,
            "subsample": 0.9,
            "colsample_bytree": 0.9,
            "reg_lambda": 10.0,
            "min_child_samples": 20,
        },
        {
            "n_estimators": 120,
            "num_leaves": 15,
            "max_depth": -1,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "reg_lambda": 1.0,
            "min_child_samples": 8,
        },
    ]


def ebm_candidates() -> list[dict[str, Any]]:
    return [
        {
            "interactions": 0,
            "max_bins": 128,
            "max_leaves": 2,
            "learning_rate": 0.04,
        },
        {
            "interactions": 5,
            "max_bins": 128,
            "max_leaves": 3,
            "learning_rate": 0.03,
        },
    ]


def fit_predict_elasticnet(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    feature_cols: list[str],
    params: dict[str, Any],
    countries: list[str],
) -> tuple[np.ndarray, Pipeline, None]:
    estimator = ElasticNet(
        alpha=params["alpha"],
        l1_ratio=params["l1_ratio"],
        max_iter=20000,
        random_state=RANDOM_STATE,
    )
    predictions, model = fit_predict_linear(
        train,
        test,
        target_col,
        feature_cols,
        estimator,
        scale_numeric=True,
        countries=countries,
    )
    return predictions, model, None


def fit_predict_xgboost(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    feature_cols: list[str],
    params: dict[str, Any],
    countries: list[str],
) -> tuple[np.ndarray, Any, pd.DataFrame]:
    if xgb is None:
        raise ImportError(f"xgboost is required: {XGB_IMPORT_ERROR}")

    train_fit = train.loc[train[target_col].notna()].copy()
    x_train = tree_matrix(train_fit, feature_cols, countries)
    x_test = tree_matrix(test, feature_cols, countries)
    y_train = train_fit[target_col]

    model = xgb.XGBRegressor(
        objective="reg:squarederror",
        tree_method="hist",
        eval_metric="rmse",
        random_state=RANDOM_STATE,
        n_jobs=1,
        **params,
    )
    model.fit(x_train, y_train)
    return np.asarray(model.predict(x_test)), model, x_test


def fit_predict_lightgbm(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    feature_cols: list[str],
    params: dict[str, Any],
    countries: list[str],
) -> tuple[np.ndarray, Any, pd.DataFrame]:
    if lgb is None:
        raise ImportError(f"lightgbm is required: {LGB_IMPORT_ERROR}")

    train_fit = train.loc[train[target_col].notna()].copy()
    x_train = tree_matrix(train_fit, feature_cols, countries)
    x_test = tree_matrix(test, feature_cols, countries)
    y_train = train_fit[target_col]

    model = lgb.LGBMRegressor(
        objective="regression",
        random_state=RANDOM_STATE,
        n_jobs=1,
        verbose=-1,
        force_col_wise=True,
        **params,
    )
    model.fit(x_train, y_train)
    return np.asarray(model.predict(x_test)), model, x_test


def fit_predict_ebm(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    feature_cols: list[str],
    params: dict[str, Any],
    countries: list[str],
) -> tuple[np.ndarray, Any, pd.DataFrame]:
    if ExplainableBoostingRegressor is None:
        raise ImportError(f"interpret is required: {EBM_IMPORT_ERROR}")

    train_fit = train.loc[train[target_col].notna()].copy()
    x_train = tree_matrix(train_fit, feature_cols, countries)
    x_test = tree_matrix(test, feature_cols, countries)
    y_train = train_fit[target_col]

    model = ExplainableBoostingRegressor(
        random_state=RANDOM_STATE,
        outer_bags=2,
        inner_bags=0,
        validation_size=0.15,
        max_rounds=1200,
        early_stopping_rounds=50,
        n_jobs=1,
        **params,
    )
    model.fit(x_train, y_train)
    return np.asarray(model.predict(x_test)), model, x_test


ModelPredictor = Callable[
    [pd.DataFrame, pd.DataFrame, str, list[str], dict[str, Any], list[str]],
    tuple[np.ndarray, Any, pd.DataFrame | None],
]


def validation_score(
    validation_frame: pd.DataFrame,
    predictions: np.ndarray,
    target_col: str,
    *,
    target_key: str,
    model_name: str,
    outer_test_year: int,
    validation_year: int,
    audit: AuditLog,
) -> tuple[float, str, int]:
    action_mask = validation_frame["is_action_window"].astype(int).to_numpy() == 1
    action_obs = int(action_mask.sum())

    if action_obs >= MIN_ACTION_VALIDATION_OBS:
        y_true = validation_frame.loc[action_mask, target_col]
        y_pred = predictions[action_mask]
        scope = "action_window"
    else:
        y_true = validation_frame[target_col]
        y_pred = predictions
        scope = "all_months_fallback"
        audit.validation_fallbacks.append(
            {
                "target": target_key,
                "model": model_name,
                "outer_test_year": outer_test_year,
                "validation_year": validation_year,
                "action_obs": action_obs,
                "fallback_metric": "all_month_rmse",
            }
        )

    return rmse(y_true, y_pred), scope, action_obs


def tune_model(
    outer_train: pd.DataFrame,
    *,
    target_key: str,
    target_col: str,
    model_name: str,
    feature_cols: list[str],
    candidates: list[dict[str, Any]],
    predictor: ModelPredictor,
    countries: list[str],
    outer_test_year: int,
    audit: AuditLog,
) -> tuple[dict[str, Any], float]:
    validation_years = [outer_test_year - 3, outer_test_year - 2, outer_test_year - 1]
    candidate_summaries: list[dict[str, Any]] = []

    for candidate_index, params in enumerate(candidates):
        fold_scores: list[float] = []
        fold_scopes: list[str] = []

        for validation_year in validation_years:
            inner_train = outer_train.loc[outer_train["year"] < validation_year].copy()
            inner_validation = outer_train.loc[
                (outer_train["year"] == validation_year)
                & outer_train[target_col].notna()
            ].copy()

            if inner_train.empty or inner_validation.empty:
                audit.warnings.append(
                    (
                        f"Skipped inner validation year {validation_year} for "
                        f"{target_key}/{model_name}/{outer_test_year}: empty split."
                    )
                )
                continue

            try:
                predictions, _, _ = predictor(
                    inner_train,
                    inner_validation,
                    target_col,
                    feature_cols,
                    params,
                    countries,
                )
                score, scope, _ = validation_score(
                    inner_validation,
                    predictions,
                    target_col,
                    target_key=target_key,
                    model_name=model_name,
                    outer_test_year=outer_test_year,
                    validation_year=validation_year,
                    audit=audit,
                )
            except Exception as exc:  # pragma: no cover - recorded for audit
                score = math.inf
                scope = "fit_failed"
                audit.warnings.append(
                    (
                        f"Candidate {candidate_index} failed for "
                        f"{target_key}/{model_name}/{outer_test_year}/"
                        f"{validation_year}: {exc}"
                    )
                )

            fold_scores.append(score)
            fold_scopes.append(scope)

        mean_score = float(np.mean(fold_scores)) if fold_scores else math.inf
        candidate_summaries.append(
            {
                "candidate_index": candidate_index,
                "params": params,
                "mean_inner_rmse": mean_score,
                "validation_scopes": sorted(set(fold_scopes)),
            }
        )

    best = min(candidate_summaries, key=lambda item: item["mean_inner_rmse"])
    if not math.isfinite(best["mean_inner_rmse"]):
        raise RuntimeError(
            f"No valid hyperparameter candidate for {target_key}/{model_name}/"
            f"{outer_test_year}."
        )

    audit.tuning_records.append(
        {
            "target": target_key,
            "model": model_name,
            "test_year": outer_test_year,
            "validation_years": validation_years,
            "selected_candidate_index": best["candidate_index"],
            "selected_params": best["params"],
            "mean_inner_rmse": best["mean_inner_rmse"],
            "candidate_summaries": candidate_summaries,
        }
    )
    return best["params"], best["mean_inner_rmse"]


def append_prediction_rows(
    rows: list[pd.DataFrame],
    test_frame: pd.DataFrame,
    target_col: str,
    predictions: np.ndarray,
    *,
    target_key: str,
    model_name: str,
    test_year: int,
) -> None:
    out = test_frame.loc[
        :,
        ["country", "date", target_col, "is_action_window"],
    ].copy()
    out = out.rename(columns={target_col: "y_true"})
    out["target"] = target_key
    out["model"] = model_name
    out["test_year"] = test_year
    out["y_pred"] = predictions
    rows.append(
        out.loc[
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
    )


def run_target(
    df: pd.DataFrame,
    target_key: str,
    countries: list[str],
    audit: AuditLog,
) -> tuple[pd.DataFrame, list[dict[str, Any]], dict[tuple[str, str], dict[str, Any]]]:
    config = TARGETS[target_key]
    target_col = config["target"]
    base_features = base_features_for_target(target_key)
    elastic_features = elasticnet_features_for_target(target_key)

    prediction_frames: list[pd.DataFrame] = []
    hyper_rows: list[dict[str, Any]] = []
    interpretation_artifacts: dict[tuple[str, str], dict[str, Any]] = {}

    tuned_models: dict[str, tuple[list[dict[str, Any]], list[str], ModelPredictor]] = {
        "ElasticNet": (
            elasticnet_candidates(),
            elastic_features,
            fit_predict_elasticnet,
        ),
        "EBM": (ebm_candidates(), base_features, fit_predict_ebm),
        "XGBoost": (xgboost_candidates(), base_features, fit_predict_xgboost),
        "LightGBM": (lightgbm_candidates(), base_features, fit_predict_lightgbm),
    }

    for test_year in OUTER_TEST_YEARS:
        train = df.loc[df["year"] < test_year].copy()
        test = df.loc[df["year"] == test_year].copy()
        test_eval = test.loc[test[target_col].notna()].copy()

        if train.empty or test_eval.empty:
            audit.warnings.append(
                f"Skipped target {target_key}, test year {test_year}: empty split."
            )
            continue

        audit.fold_records.append(
            {
                "target": target_key,
                "test_year": test_year,
                "train_start": train["date"].min().date().isoformat(),
                "train_end": train["date"].max().date().isoformat(),
                "test_start": test_eval["date"].min().date().isoformat(),
                "test_end": test_eval["date"].max().date().isoformat(),
                "train_rows_with_target": int(train[target_col].notna().sum()),
                "test_rows_with_target": int(len(test_eval)),
                "test_action_rows": int(test_eval["is_action_window"].sum()),
            }
        )

        zero_predictions = np.zeros(len(test_eval), dtype=float)
        append_prediction_rows(
            prediction_frames,
            test_eval,
            target_col,
            zero_predictions,
            target_key=target_key,
            model_name="ZeroChange",
            test_year=test_year,
        )
        hyper_rows.append(
            {
                "target": target_key,
                "model": "ZeroChange",
                "test_year": test_year,
                "selected_hyperparameters": "{}",
                "mean_inner_rmse": np.nan,
                "notes": "No hyperparameters.",
            }
        )

        ols_predictions, _ = fit_predict_policy_ols(
            train, test_eval, target_col, countries
        )
        append_prediction_rows(
            prediction_frames,
            test_eval,
            target_col,
            ols_predictions,
            target_key=target_key,
            model_name="PolicyLagFE_OLS",
            test_year=test_year,
        )
        hyper_rows.append(
            {
                "target": target_key,
                "model": "PolicyLagFE_OLS",
                "test_year": test_year,
                "selected_hyperparameters": "{}",
                "mean_inner_rmse": np.nan,
                "notes": "Country fixed effects with policy-rate-change lags.",
            }
        )

        for model_name, ref_rate in [
            ("ECM_policy", "policy_rate"),
            ("ECM_euribor", "euribor_3m"),
        ]:
            ecm_predictions, _, diagnostics = fit_predict_ecm(
                train,
                test,
                target_key,
                ref_rate,
                countries,
                audit,
                test_year=test_year,
            )
            append_prediction_rows(
                prediction_frames,
                test_eval,
                target_col,
                ecm_predictions,
                target_key=target_key,
                model_name=model_name,
                test_year=test_year,
            )
            hyper_rows.append(
                {
                    "target": target_key,
                    "model": model_name,
                    "test_year": test_year,
                    "selected_hyperparameters": json.dumps(
                        {
                            "reference_rate": ref_rate,
                            "long_run_beta": diagnostics["long_run_beta"],
                            "fold_specific_ect": True,
                        },
                        sort_keys=True,
                    ),
                    "mean_inner_rmse": np.nan,
                    "notes": "Long-run ECT estimated only inside outer training fold.",
                }
            )

        for model_name, (candidates, feature_cols, predictor) in tuned_models.items():
            selected_params, inner_score = tune_model(
                train,
                target_key=target_key,
                target_col=target_col,
                model_name=model_name,
                feature_cols=feature_cols,
                candidates=candidates,
                predictor=predictor,
                countries=countries,
                outer_test_year=test_year,
                audit=audit,
            )
            predictions, model, x_test = predictor(
                train,
                test_eval,
                target_col,
                feature_cols,
                selected_params,
                countries,
            )
            append_prediction_rows(
                prediction_frames,
                test_eval,
                target_col,
                predictions,
                target_key=target_key,
                model_name=model_name,
                test_year=test_year,
            )
            hyper_rows.append(
                {
                    "target": target_key,
                    "model": model_name,
                    "test_year": test_year,
                    "selected_hyperparameters": json.dumps(
                        selected_params, sort_keys=True
                    ),
                    "mean_inner_rmse": inner_score,
                    "notes": "Selected by date-based inner validation.",
                }
            )

            if test_year == max(OUTER_TEST_YEARS) and model_name in {
                "EBM",
                "XGBoost",
                "LightGBM",
            }:
                interpretation_artifacts[(target_key, model_name)] = {
                    "model": model,
                    "x_test": x_test,
                    "test_frame": test_eval.copy(),
                    "feature_cols": feature_cols,
                    "params": selected_params,
                }

    predictions = pd.concat(prediction_frames, ignore_index=True)
    return predictions, hyper_rows, interpretation_artifacts


def performance_table(predictions: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for model_name in MODEL_ORDER:
        model_df = predictions.loc[predictions["model"] == model_name]
        if model_df.empty:
            continue
        action_df = model_df.loc[model_df["is_action_window"].astype(int) == 1]
        rows.append(
            {
                "model": model_name,
                "action_window_rmse": rmse(action_df["y_true"], action_df["y_pred"])
                if not action_df.empty
                else np.nan,
                "all_month_rmse": rmse(model_df["y_true"], model_df["y_pred"]),
                "action_window_mae": float(
                    mean_absolute_error(action_df["y_true"], action_df["y_pred"])
                )
                if not action_df.empty
                else np.nan,
                "all_month_mae": float(
                    mean_absolute_error(model_df["y_true"], model_df["y_pred"])
                ),
                "n_action_window": int(len(action_df)),
                "n_all_months": int(len(model_df)),
            }
        )

    table = pd.DataFrame(rows)
    order_map = {model: index for index, model in enumerate(MODEL_ORDER)}
    table["model_order"] = table["model"].map(order_map)
    table = table.sort_values("model_order").drop(columns=["model_order"])
    return table


def make_feature_set_rows(countries: list[str]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []

    def add_rows(
        *,
        target_key: str,
        model_name: str,
        features: list[str],
        group: str,
    ) -> None:
        for position, feature in enumerate(features, start=1):
            rows.append(
                {
                    "target": target_key,
                    "model": model_name,
                    "feature_order": position,
                    "feature": feature,
                    "feature_group": group,
                }
            )

    for target_key in TARGETS:
        base_features = base_features_for_target(target_key)
        elastic_features = elasticnet_features_for_target(target_key)

        add_rows(
            target_key=target_key,
            model_name="ZeroChange",
            features=["no_features_predicts_zero"],
            group="baseline",
        )

        add_rows(
            target_key=target_key,
            model_name="PolicyLagFE_OLS",
            features=linear_feature_names(policy_ols_features(), countries),
            group="linear_input_plus_missing_indicators_and_country_fe",
        )

        for model_name, ref_rate in [
            ("ECM_policy", "policy_rate"),
            ("ECM_euribor", "euribor_3m"),
        ]:
            add_rows(
                target_key=target_key,
                model_name=model_name,
                features=linear_feature_names(ecm_features(ref_rate), countries),
                group="ecm_short_run_input_plus_missing_indicators_and_country_fe",
            )

        add_rows(
            target_key=target_key,
            model_name="ElasticNet",
            features=linear_feature_names(elastic_features, countries),
            group="elasticnet_allowlist_interactions_missing_indicators_country_fe",
        )

        tree_features = base_features + country_dummy_names(
            countries, drop_first=False
        )
        for model_name in ["EBM", "XGBoost", "LightGBM"]:
            add_rows(
                target_key=target_key,
                model_name=model_name,
                features=tree_features,
                group="tree_allowlist_plus_country_indicators_native_missing",
            )

    return pd.DataFrame(rows)


def save_performance_plot(
    performance_by_target: dict[str, pd.DataFrame], output_path: Path
) -> None:
    plot_rows: list[pd.DataFrame] = []
    for target_key, table in performance_by_target.items():
        temp = table.copy()
        temp["target"] = TARGETS[target_key]["label"]
        plot_rows.append(temp)

    plot_df = pd.concat(plot_rows, ignore_index=True)
    plot_df["model"] = pd.Categorical(
        plot_df["model"], categories=MODEL_ORDER, ordered=True
    )
    plot_df = plot_df.sort_values(["target", "model"])

    fig, ax = plt.subplots(figsize=(11, 5.5))
    targets = list(performance_by_target.keys())
    x = np.arange(len(MODEL_ORDER))
    width = 0.36
    offsets = np.linspace(-width / 2, width / 2, len(targets))
    colors = {"nfc": "#1f77b4", "hh": "#2ca02c"}

    for offset, target_key in zip(offsets, targets):
        target_table = performance_by_target[target_key].set_index("model")
        values = [
            target_table.loc[model, "action_window_rmse"]
            if model in target_table.index
            else np.nan
            for model in MODEL_ORDER
        ]
        ax.bar(
            x + offset,
            values,
            width=width,
            label=TARGETS[target_key]["label"],
            color=colors[target_key],
            alpha=0.86,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(MODEL_ORDER, rotation=35, ha="right")
    ax.set_ylabel("Action-window RMSE")
    ax.set_title("Pseudo-out-of-sample action-window RMSE, 2013-2025")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def safe_feature_name(feature: str) -> str:
    return (
        feature.replace(" ", "_")
        .replace("/", "_")
        .replace("\\", "_")
        .replace("&", "and")
        .replace(":", "_")
    )


def generate_shap_figures(
    artifacts: dict[tuple[str, str], dict[str, Any]], audit: AuditLog
) -> None:
    if shap is None:
        audit.warnings.append(f"Skipped SHAP figures: {SHAP_IMPORT_ERROR}")
        return

    for (target_key, model_name), artifact in artifacts.items():
        if model_name not in {"XGBoost", "LightGBM"}:
            continue

        model = artifact["model"]
        x_test: pd.DataFrame = artifact["x_test"]
        if x_test is None or x_test.empty:
            audit.warnings.append(f"Skipped SHAP for {target_key}/{model_name}: no X.")
            continue

        try:
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(x_test)
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            shap_values = np.asarray(shap_values)
        except Exception as exc:  # pragma: no cover - depends on optional package
            audit.warnings.append(
                f"Skipped SHAP for {target_key}/{model_name}: {exc}"
            )
            continue

        mean_abs = np.abs(shap_values).mean(axis=0)
        importance = (
            pd.DataFrame({"feature": x_test.columns, "mean_abs_shap": mean_abs})
            .sort_values("mean_abs_shap", ascending=False)
            .head(18)
        )

        fig, ax = plt.subplots(figsize=(8, 5.5))
        ax.barh(
            importance["feature"][::-1],
            importance["mean_abs_shap"][::-1],
            color="#4c78a8",
        )
        ax.set_xlabel("Mean absolute SHAP value")
        ax.set_title(f"{TARGETS[target_key]['label']} {model_name} SHAP importance")
        fig.tight_layout()
        fig.savefig(
            FIGURE_DIR
            / f"shap_{target_key}_{model_name.lower()}_mean_abs.png",
            dpi=180,
        )
        plt.close(fig)

        relevant_groups = [
            ["dpolicy_rate", "dpolicy_rate_lag1", "dpolicy_rate_lag2", "dpolicy_rate_lag3"],
            ["sovereign_spread_lag1", "npl_ratio", "capital_ratio", "hhi"],
        ]
        for group in relevant_groups:
            available = [feature for feature in group if feature in x_test.columns]
            if not available:
                continue
            selected = max(
                available,
                key=lambda feature: mean_abs[list(x_test.columns).index(feature)],
            )
            idx = list(x_test.columns).index(selected)
            fig, ax = plt.subplots(figsize=(6.5, 4.5))
            ax.scatter(
                x_test[selected],
                shap_values[:, idx],
                s=18,
                alpha=0.65,
                color="#4c78a8",
                edgecolor="none",
            )
            ax.axhline(0, color="black", linewidth=0.8, alpha=0.6)
            ax.set_xlabel(selected)
            ax.set_ylabel("SHAP value")
            ax.set_title(
                f"{TARGETS[target_key]['label']} {model_name}: {selected}"
            )
            fig.tight_layout()
            fig.savefig(
                FIGURE_DIR
                / (
                    f"shap_{target_key}_{model_name.lower()}_"
                    f"{safe_feature_name(selected)}_dependence.png"
                ),
                dpi=180,
            )
            plt.close(fig)


def generate_ebm_figures(
    artifacts: dict[tuple[str, str], dict[str, Any]], audit: AuditLog
) -> None:
    for (target_key, model_name), artifact in artifacts.items():
        if model_name != "EBM":
            continue

        model = artifact["model"]
        try:
            explanation = model.explain_global()
            summary = explanation.data()
        except Exception as exc:  # pragma: no cover - optional package behavior
            audit.warnings.append(f"Skipped EBM figures for {target_key}: {exc}")
            continue

        importance = (
            pd.DataFrame(
                {"term": summary["names"], "importance": summary["scores"]}
            )
            .sort_values("importance", ascending=False)
            .head(18)
        )

        fig, ax = plt.subplots(figsize=(8, 5.5))
        ax.barh(
            importance["term"][::-1],
            importance["importance"][::-1],
            color="#59a14f",
        )
        ax.set_xlabel("EBM term importance")
        ax.set_title(f"{TARGETS[target_key]['label']} EBM term importance")
        fig.tight_layout()
        fig.savefig(FIGURE_DIR / f"ebm_{target_key}_term_importance.png", dpi=180)
        plt.close(fig)

        term_names = list(getattr(model, "term_names_", []))
        selected_terms = [
            "dpolicy_rate",
            "dpolicy_rate_lag1",
            "sovereign_spread_lag1",
            "npl_ratio",
            "capital_ratio",
            "hhi",
        ]

        for term in selected_terms:
            if term not in term_names:
                continue
            term_index = term_names.index(term)
            try:
                term_data = explanation.data(term_index)
            except Exception:
                continue
            if term_data.get("type") != "univariate":
                continue

            names = np.asarray(term_data["names"])
            scores = np.asarray(term_data["scores"], dtype=float)
            try:
                x_values = names.astype(float)
            except (TypeError, ValueError):
                x_values = np.arange(len(names), dtype=float)

            if len(x_values) == len(scores) + 1:
                x_plot = (x_values[:-1] + x_values[1:]) / 2.0
            elif len(x_values) == len(scores):
                x_plot = x_values
            else:
                x_plot = np.arange(len(scores), dtype=float)

            fig, ax = plt.subplots(figsize=(6.5, 4.5))
            ax.plot(x_plot, scores, marker="o", linewidth=1.6, color="#59a14f")
            ax.axhline(0, color="black", linewidth=0.8, alpha=0.6)
            ax.set_xlabel(term)
            ax.set_ylabel("EBM term contribution")
            ax.set_title(f"{TARGETS[target_key]['label']} EBM: {term}")
            fig.tight_layout()
            fig.savefig(
                FIGURE_DIR / f"ebm_{target_key}_{safe_feature_name(term)}.png",
                dpi=180,
            )
            plt.close(fig)


def write_audit_report(
    df: pd.DataFrame,
    countries: list[str],
    performance_by_target: dict[str, pd.DataFrame],
    predictions_by_target: dict[str, pd.DataFrame],
    feature_sets: pd.DataFrame,
    audit: AuditLog,
) -> None:
    fold_df = pd.DataFrame(audit.fold_records)
    fallback_df = pd.DataFrame(audit.validation_fallbacks)
    ecm_df = pd.DataFrame(audit.ecm_diagnostics)

    leakage_ok = True
    if not fold_df.empty:
        leakage_ok = bool(
            (
                pd.to_datetime(fold_df["train_end"])
                < pd.to_datetime(fold_df["test_start"])
            ).all()
        )

    prediction_count_rows: list[dict[str, Any]] = []
    for target_key, predictions in predictions_by_target.items():
        counts = predictions.groupby("model").size()
        same_count = counts.nunique() == 1
        for model_name, count in counts.items():
            prediction_count_rows.append(
                {
                    "target": target_key,
                    "model": model_name,
                    "prediction_rows": int(count),
                    "same_count_within_target": bool(same_count),
                }
            )
    prediction_counts = pd.DataFrame(prediction_count_rows)

    all_allowlisted_features = sorted(
        {
            feature
            for feature in feature_sets["feature"].unique()
            if not feature.startswith("country_")
            and not feature.endswith("_missing")
            and feature != "no_features_predicts_zero"
            and not feature.startswith("ECT_")
        }
    )
    missing_counts = (
        df.loc[:, [feature for feature in all_allowlisted_features if feature in df]]
        .isna()
        .sum()
        .sort_values(ascending=False)
    )

    lines: list[str] = []
    lines.append("# Modeling Pipeline Audit")
    lines.append("")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("")
    lines.append("## Data")
    lines.append("")
    lines.append(f"- Source: `{DATA_PATH.relative_to(PROJECT_ROOT)}`")
    lines.append(f"- Rows: {len(df):,}")
    lines.append(f"- Countries: {len(countries)}")
    lines.append(
        f"- Period: {df['date'].min().date().isoformat()} to "
        f"{df['date'].max().date().isoformat()}"
    )
    lines.append("- Old exploratory RMSE outputs were not read or reused.")
    lines.append("")
    lines.append("## Leakage Checks")
    lines.append("")
    lines.append(
        f"- All outer folds have train_end earlier than test_start: {leakage_ok}"
    )
    lines.append("- Hyperparameter tuning used validation years Y-3, Y-2, and Y-1.")
    lines.append("- No global feature-missingness drop was performed.")
    lines.append("- Linear imputers and scalers are fit inside each train split.")
    lines.append("- ECM long-run residuals are estimated separately inside each fold.")
    lines.append("- `is_action_window` is used for scoring, not as a model feature.")
    lines.append("")
    lines.append("## Model Suite")
    lines.append("")
    for index, model_name in enumerate(MODEL_ORDER, start=1):
        lines.append(f"{index}. {model_name}")
    lines.append("")

    lines.append("## Outer Fold Counts")
    lines.append("")
    if not fold_df.empty:
        lines.append(df_to_markdown(fold_df))
    lines.append("")

    lines.append("## Prediction Row Count Check")
    lines.append("")
    if not prediction_counts.empty:
        lines.append(df_to_markdown(prediction_counts))
    lines.append("")

    lines.append("## Performance Summary")
    lines.append("")
    for target_key, table in performance_by_target.items():
        lines.append(f"### {TARGETS[target_key]['label']}")
        lines.append("")
        lines.append(df_to_markdown(table))
        lines.append("")

    lines.append("## Inner Validation Fallbacks")
    lines.append("")
    if fallback_df.empty:
        lines.append("No inner validation fallback was needed.")
    else:
        lines.append(
            "Some validation years had fewer than "
            f"{MIN_ACTION_VALIDATION_OBS} action-window observations, so "
            "all-month RMSE was used for that inner validation fold."
        )
        lines.append("")
        fallback_display = fallback_df.drop_duplicates().sort_values(
            ["target", "model", "outer_test_year", "validation_year"]
        )
        lines.append(df_to_markdown(fallback_display, max_rows=160))
    lines.append("")

    lines.append("## ECM Fold-Specific Long-Run Coefficients")
    lines.append("")
    if not ecm_df.empty:
        cols = [
            "target",
            "test_year",
            "ref_rate",
            "n_long_run_train",
            "long_run_beta",
            "long_run_train_start",
            "long_run_train_end",
        ]
        lines.append(df_to_markdown(ecm_df.loc[:, cols]))
    lines.append("")

    lines.append("## Feature Missingness Before Fold-Level Handling")
    lines.append("")
    if not missing_counts.empty:
        lines.append(df_to_markdown(missing_counts.to_frame("missing_rows"), index=True))
    lines.append("")

    lines.append("## Feature Set File")
    lines.append("")
    lines.append(
        "`outputs/tables/model_feature_sets.csv` contains the explicit "
        "allowlisted features, generated missing indicators for linear models, "
        "and country indicators."
    )
    lines.append("")

    if audit.warnings:
        lines.append("## Warnings")
        lines.append("")
        for warning in audit.warnings:
            lines.append(f"- {warning}")
        lines.append("")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "modeling_audit.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_and_engineer_panel()
    countries = sorted(df["country"].unique())
    audit = AuditLog()

    predictions_by_target: dict[str, pd.DataFrame] = {}
    performance_by_target: dict[str, pd.DataFrame] = {}
    all_hyper_rows: list[dict[str, Any]] = []
    all_artifacts: dict[tuple[str, str], dict[str, Any]] = {}

    for target_key in TARGETS:
        predictions, hyper_rows, artifacts = run_target(
            df, target_key, countries, audit
        )
        predictions_by_target[target_key] = predictions
        performance_by_target[target_key] = performance_table(predictions)
        all_hyper_rows.extend(hyper_rows)
        all_artifacts.update(artifacts)

        predictions.to_csv(
            TABLE_DIR / f"model_predictions_{target_key}.csv", index=False
        )
        performance_by_target[target_key].to_csv(
            TABLE_DIR / f"model_performance_{target_key}.csv", index=False
        )

    hyperparameters = pd.DataFrame(all_hyper_rows)
    hyperparameters = hyperparameters.sort_values(
        ["target", "test_year", "model"],
        key=lambda series: series.map({m: i for i, m in enumerate(MODEL_ORDER)})
        if series.name == "model"
        else series,
    )
    hyperparameters.to_csv(TABLE_DIR / "model_hyperparameters.csv", index=False)

    feature_sets = make_feature_set_rows(countries)
    feature_sets.to_csv(TABLE_DIR / "model_feature_sets.csv", index=False)

    save_performance_plot(
        performance_by_target,
        FIGURE_DIR / "model_performance_action_windows.png",
    )
    generate_shap_figures(all_artifacts, audit)
    generate_ebm_figures(all_artifacts, audit)

    write_audit_report(
        df,
        countries,
        performance_by_target,
        predictions_by_target,
        feature_sets,
        audit,
    )

    print("Final modeling pipeline completed.")
    for target_key, table in performance_by_target.items():
        print(f"\n{TARGETS[target_key]['label']} performance")
        print(table.to_string(index=False))


if __name__ == "__main__":
    main()
