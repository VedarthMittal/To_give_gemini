"""Compare non-causal scalar-model feature summaries on the final OOS fold."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

import extension_utils as utils

FINAL_TEST_YEAR = 2025


def clean_feature_name(name: str) -> str:
    return name.split("__", maxsplit=1)[-1]


def feature_group(feature: str) -> str:
    if "_x_" in feature or " & " in feature:
        return "interaction"
    if feature.endswith("_missing"):
        return "missing_indicator"
    if feature.startswith("country_"):
        return "country_fixed_effect"
    if "target_lag" in feature or "level_lag" in feature:
        return "dependent_variable_history"
    if "lag" in feature:
        return "lagged_predictor"
    return "other"


def add_normalized_ranks(rows: list[dict[str, Any]]) -> pd.DataFrame:
    table = pd.DataFrame(rows)
    table["absolute_value"] = table["value"].abs()
    total = table.groupby(["target", "model", "measure"])["absolute_value"].transform(
        "sum"
    )
    table["normalized_within_model_measure"] = np.where(
        total > 0, table["absolute_value"] / total, 0.0
    )
    table["rank_within_model_measure"] = (
        table.groupby(["target", "model", "measure"])["absolute_value"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    return table.sort_values(
        ["target", "model", "measure", "rank_within_model_measure", "feature"]
    ).reset_index(drop=True)


def fit_elasticnet_rows(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    target_key: str,
    target_col: str,
    countries: list[str],
) -> list[dict[str, Any]]:
    features = utils.baseline.elasticnet_features_for_target(target_key)
    params = utils.selected_baseline_params(target_key, "ElasticNet", FINAL_TEST_YEAR)
    _, pipeline, _ = utils.baseline.fit_predict_elasticnet(
        train, test, target_col, features, params, countries
    )
    x_test_raw, _ = utils.baseline.add_linear_missing_indicators(test, features)
    transformed = np.asarray(pipeline.named_steps["preprocess"].transform(x_test_raw))
    names = [
        clean_feature_name(name)
        for name in pipeline.named_steps["preprocess"].get_feature_names_out()
    ]
    coefficients = np.asarray(pipeline.named_steps["model"].coef_)
    contributions = np.mean(np.abs(transformed * coefficients), axis=0)
    rows: list[dict[str, Any]] = []

    for feature, coefficient, contribution in zip(
        names, coefficients, contributions, strict=True
    ):
        common = {
            "target": target_key,
            "feature": feature,
            "feature_group": feature_group(feature),
            "is_interaction": feature_group(feature) == "interaction",
            "interpretation_scope": "final_2025_outer_test_fold",
        }
        rows.append(
            {
                **common,
                "model": "ElasticNet",
                "measure": "standardized_coefficient_or_dummy_indicator",
                "value": float(coefficient),
                "sign": "positive"
                if coefficient > 0
                else "negative"
                if coefficient < 0
                else "zero",
            }
        )
        rows.append(
            {
                **common,
                "model": "ElasticNet",
                "measure": "mean_abs_linear_contribution",
                "value": float(contribution),
                "sign": "",
            }
        )
    return rows


def fit_shap_rows(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    target_key: str,
    target_col: str,
    countries: list[str],
    model_name: str,
) -> list[dict[str, Any]]:
    features = utils.baseline.base_features_for_target(target_key)
    params = utils.selected_baseline_params(target_key, model_name, FINAL_TEST_YEAR)
    if model_name == "XGBoost":
        _, model, x_test = utils.baseline.fit_predict_xgboost(
            train, test, target_col, features, params, countries
        )
    elif model_name == "LightGBM":
        _, model, x_test = utils.baseline.fit_predict_lightgbm(
            train, test, target_col, features, params, countries
        )
    else:  # pragma: no cover - protected by callers
        raise ValueError(f"Unsupported SHAP model {model_name}.")

    shap_values = np.asarray(shap.TreeExplainer(model).shap_values(x_test))
    importance = np.mean(np.abs(shap_values), axis=0)
    rows = []
    for feature, value in zip(x_test.columns, importance, strict=True):
        rows.append(
            {
                "target": target_key,
                "model": model_name,
                "measure": "mean_abs_shap",
                "feature": str(feature),
                "value": float(value),
                "sign": "",
                "feature_group": feature_group(str(feature)),
                "is_interaction": False,
                "interpretation_scope": "final_2025_outer_test_fold",
            }
        )
    return rows


def fit_ebm_rows(
    train: pd.DataFrame,
    test: pd.DataFrame,
    *,
    target_key: str,
    target_col: str,
    countries: list[str],
) -> list[dict[str, Any]]:
    features = utils.baseline.base_features_for_target(target_key)
    params = utils.selected_baseline_params(target_key, "EBM", FINAL_TEST_YEAR)
    _, model, _ = utils.baseline.fit_predict_ebm(
        train, test, target_col, features, params, countries
    )
    importance = np.asarray(model.term_importances())
    rows = []
    for feature, value in zip(model.term_names_, importance, strict=True):
        feature = str(feature)
        rows.append(
            {
                "target": target_key,
                "model": "EBM",
                "measure": "ebm_global_importance",
                "feature": feature,
                "value": float(value),
                "sign": "",
                "feature_group": feature_group(feature),
                "is_interaction": " & " in feature,
                "interpretation_scope": "final_2025_outer_test_fold",
            }
        )
    return rows


def plot_model_comparison(table: pd.DataFrame, target_key: str) -> None:
    preferred = {
        "ElasticNet": "mean_abs_linear_contribution",
        "XGBoost": "mean_abs_shap",
        "LightGBM": "mean_abs_shap",
        "EBM": "ebm_global_importance",
    }
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    colors = {
        "ElasticNet": "#35618d",
        "XGBoost": "#b24c4c",
        "LightGBM": "#36835b",
        "EBM": "#7b5aa6",
    }
    for axis, model_name in zip(axes.flat, preferred, strict=True):
        subset = table.loc[
            (table["model"] == model_name)
            & (table["measure"] == preferred[model_name])
        ].nsmallest(10, "rank_within_model_measure")
        subset = subset.sort_values("normalized_within_model_measure")
        axis.barh(
            subset["feature"],
            subset["normalized_within_model_measure"],
            color=colors[model_name],
        )
        axis.set_title(model_name)
        axis.set_xlabel("Within-model normalized magnitude")
        axis.tick_params(axis="y", labelsize=8)
        axis.grid(axis="x", alpha=0.25)
    fig.suptitle(
        f"{target_key.upper()}: non-causal feature summaries on the 2025 OOS fold",
        fontsize=13,
    )
    fig.tight_layout()
    fig.savefig(utils.FIGURE_DIR / f"feature_comparison_{target_key}.png", dpi=220)
    plt.close(fig)


def plot_elasticnet(table: pd.DataFrame, target_key: str) -> None:
    coefficients = table.loc[
        (table["model"] == "ElasticNet")
        & (table["measure"] == "standardized_coefficient_or_dummy_indicator")
    ].copy()
    contributions = table.loc[
        (table["model"] == "ElasticNet")
        & (table["measure"] == "mean_abs_linear_contribution")
    ].set_index("feature")
    top = coefficients.nlargest(15, "absolute_value").copy()
    top["mean_abs_contribution"] = top["feature"].map(contributions["value"])
    top = top.sort_values("value")
    colors = np.where(top["value"] >= 0, "#35765c", "#ad4e4e")

    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    axes[0].barh(top["feature"], top["value"], color=colors)
    axes[0].axvline(0, color="#333333", linewidth=0.8)
    axes[0].set_title("ElasticNet coefficient")
    axes[0].set_xlabel("Standardized numeric coefficient or dummy-indicator coefficient")
    axes[1].barh(top["feature"], top["mean_abs_contribution"], color="#35618d")
    axes[1].set_title("Average absolute linear contribution")
    axes[1].set_xlabel("Mean absolute beta_j x_j")
    for axis in axes:
        axis.tick_params(axis="y", labelsize=8)
        axis.grid(axis="x", alpha=0.25)
    fig.suptitle(f"{target_key.upper()}: ElasticNet summaries on the 2025 OOS fold")
    fig.tight_layout()
    fig.savefig(
        utils.FIGURE_DIR / f"elasticnet_coefficient_vs_contribution_{target_key}.png",
        dpi=220,
    )
    plt.close(fig)


def run_target(
    panel: pd.DataFrame, target_key: str, countries: list[str]
) -> tuple[pd.DataFrame, dict[str, Any]]:
    target_col = utils.baseline.TARGETS[target_key]["target"]
    train = panel.loc[panel["year"] < FINAL_TEST_YEAR].copy()
    test = panel.loc[
        (panel["year"] == FINAL_TEST_YEAR) & panel[target_col].notna()
    ].copy()
    split_audit = utils.assert_temporal_order(
        train, test, split_name=f"feature_comparison_{target_key}_{FINAL_TEST_YEAR}"
    )
    rows: list[dict[str, Any]] = []
    rows.extend(
        fit_elasticnet_rows(
            train,
            test,
            target_key=target_key,
            target_col=target_col,
            countries=countries,
        )
    )
    for model_name in ["XGBoost", "LightGBM"]:
        rows.extend(
            fit_shap_rows(
                train,
                test,
                target_key=target_key,
                target_col=target_col,
                countries=countries,
                model_name=model_name,
            )
        )
    rows.extend(
        fit_ebm_rows(
            train,
            test,
            target_key=target_key,
            target_col=target_col,
            countries=countries,
        )
    )
    table = add_normalized_ranks(rows)
    table.to_csv(utils.TABLE_DIR / f"feature_comparison_{target_key}.csv", index=False)
    plot_model_comparison(table, target_key)
    plot_elasticnet(table, target_key)
    return table, split_audit


def write_audit(results: dict[str, pd.DataFrame], splits: list[dict[str, Any]]) -> None:
    lines = [
        "# Feature Comparison Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Scope",
        "",
        "The extension refits the frozen scalar model specifications on data before "
        "2025 and summarizes feature behaviour on the 2025 outer-test fold. "
        "Frozen 2025 hyperparameters are reused. These are post-hoc descriptive "
        "summaries, not causal estimates.",
        "",
        "ElasticNet numeric coefficients are on the standardized training-fold "
        "scale. Country fixed-effect dummy coefficients remain indicator "
        "coefficients and are labelled accordingly. The separate average absolute "
        "linear contribution is `mean(abs(beta_j * x_j_scaled))` on 2025 rows.",
        "",
        "XGBoost and LightGBM columns report mean absolute SHAP values. EBM columns "
        "report EBM global importance. Raw values are not directly interchangeable "
        "across explanation methods; normalized magnitudes are used only for a "
        "careful within-model visual comparison.",
        "",
        "Correlated predictors can redistribute coefficients and attribution "
        "magnitudes. Interaction terms remain explicitly marked. None of the "
        "summaries should be described as a causal policy effect.",
        "",
        "## Temporal Checks",
        "",
        utils.baseline.df_to_markdown(pd.DataFrame(splits)),
        "",
    ]
    for target_key, table in results.items():
        primary = table.loc[
            (
                (table["model"] == "ElasticNet")
                & (table["measure"] == "mean_abs_linear_contribution")
            )
            | (
                (table["model"] == "XGBoost")
                & (table["measure"] == "mean_abs_shap")
            )
            | (
                (table["model"] == "LightGBM")
                & (table["measure"] == "mean_abs_shap")
            )
            | (
                (table["model"] == "EBM")
                & (table["measure"] == "ebm_global_importance")
            )
        ]
        top = (
            primary.loc[primary["rank_within_model_measure"] <= 5]
            .loc[
                :,
                [
                    "model",
                    "measure",
                    "feature",
                    "feature_group",
                    "value",
                    "normalized_within_model_measure",
                ],
            ]
            .sort_values(["model", "normalized_within_model_measure"], ascending=[True, False])
        )
        lines.extend(
            [
                f"## {target_key.upper()} Top Summaries",
                "",
                utils.baseline.df_to_markdown(top.round(6)),
                "",
            ]
        )
    lines.extend(
        [
            "## Outputs",
            "",
            "- `outputs/tables/feature_comparison_nfc.csv`",
            "- `outputs/tables/feature_comparison_hh.csv`",
            "- `outputs/figures/feature_comparison_nfc.png`",
            "- `outputs/figures/feature_comparison_hh.png`",
            "- `outputs/figures/elasticnet_coefficient_vs_contribution_nfc.png`",
            "- `outputs/figures/elasticnet_coefficient_vs_contribution_hh.png`",
            "",
        ]
    )
    (utils.REPORT_DIR / "feature_comparison_audit.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    panel = utils.load_panel()
    countries = utils.countries_from(panel)
    results: dict[str, pd.DataFrame] = {}
    splits: list[dict[str, Any]] = []
    for target_key in ["nfc", "hh"]:
        table, split = run_target(panel, target_key, countries)
        results[target_key] = table
        splits.append(split)
    write_audit(results, splits)
    print("Feature comparison completed on the final 2025 outer-test fold.")


if __name__ == "__main__":
    main()
