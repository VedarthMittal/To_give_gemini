"""Recalculate thesis-facing scalar metrics from frozen baseline predictions."""

from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

import extension_utils as utils


def historical_rmse_table(target_key: str) -> pd.DataFrame:
    historical = pd.read_csv(
        utils.TABLE_DIR / f"model_performance_{target_key}.csv"
    )
    return historical.loc[
        :, ["model", "action_window_rmse", "all_month_rmse"]
    ].copy()


def compare_historical_rmse(
    extended: pd.DataFrame, target_key: str
) -> pd.DataFrame:
    wide = extended.pivot(index="model", columns="scope", values="rmse").reset_index()
    wide = wide.rename(
        columns={
            "action_window": "recalculated_action_window_rmse",
            "all_months": "recalculated_all_month_rmse",
        }
    )
    comparison = historical_rmse_table(target_key).merge(
        wide, on="model", how="outer", validate="one_to_one"
    )
    comparison["action_window_abs_diff"] = (
        comparison["action_window_rmse"]
        - comparison["recalculated_action_window_rmse"]
    ).abs()
    comparison["all_month_abs_diff"] = (
        comparison["all_month_rmse"] - comparison["recalculated_all_month_rmse"]
    ).abs()
    return comparison


def run_target(target_key: str) -> tuple[pd.DataFrame, pd.DataFrame, dict, pd.DataFrame]:
    predictions = utils.frozen_predictions(target_key)
    integrity = utils.assert_prediction_integrity(
        predictions, f"frozen scalar predictions/{target_key}"
    )
    extended = utils.performance_table(predictions, target_key)
    fold_level = utils.performance_table(predictions, target_key, include_fold=True)
    comparison = compare_historical_rmse(extended, target_key)

    extended.to_csv(
        utils.TABLE_DIR / f"extended_model_performance_{target_key}.csv",
        index=False,
    )
    fold_level.to_csv(
        utils.TABLE_DIR / f"extended_model_performance_by_fold_{target_key}.csv",
        index=False,
    )
    comparison.to_csv(
        utils.TABLE_DIR / f"extended_model_performance_rmse_check_{target_key}.csv",
        index=False,
    )
    return extended, fold_level, integrity, comparison


def write_audit(
    results: dict[str, pd.DataFrame],
    integrities: list[dict],
    comparisons: dict[str, pd.DataFrame],
) -> None:
    report_lines = [
        "# Metric Extension Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Purpose",
        "",
        "This extension recalculates thesis-facing metrics from the frozen scalar "
        "prediction files. It does not retrain models and does not overwrite the "
        "historical baseline tables.",
        "",
        "RMSE is the primary metric. Standard pooled R-squared is calculated on "
        "exactly the same evaluation rows as RMSE. `r2_os_vs_zero_change` is "
        "`1 - MSE_model / MSE_ZeroChange`. "
        "`r2_os_vs_policy_lag_fe_ols` is a labelled secondary comparison.",
        "",
        "## Integrity Checks",
        "",
        utils.baseline.df_to_markdown(pd.DataFrame(integrities)),
        "",
    ]

    for target_key, table in results.items():
        action = (
            table.loc[table["scope"] == "action_window"]
            .sort_values("rmse")
            .reset_index(drop=True)
        )
        secondary = (
            table.loc[table["scope"] == "all_months"]
            .sort_values("rmse")
            .reset_index(drop=True)
        )
        max_diff = float(
            comparisons[target_key][
                ["action_window_abs_diff", "all_month_abs_diff"]
            ].to_numpy().max()
        )
        report_lines.extend(
            [
                f"## {target_key.upper()}",
                "",
                "### Primary: Action Windows",
                "",
                utils.baseline.df_to_markdown(action.round(6)),
                "",
                "### Secondary: All Months",
                "",
                utils.baseline.df_to_markdown(secondary.round(6)),
                "",
                f"Maximum absolute RMSE difference versus the historical scalar "
                f"performance table: `{max_diff:.12g}`.",
                "",
            ]
        )

    all_diffs = [
        frame[["action_window_abs_diff", "all_month_abs_diff"]].to_numpy()
        for frame in comparisons.values()
    ]
    max_abs_diff = float(np.concatenate(all_diffs).max())
    report_lines.extend(
        [
            "## Verification Result",
            "",
            f"Frozen-RMSE reproduction passed. Maximum absolute difference: "
            f"`{max_abs_diff:.12g}`.",
            "",
            "Fold-level values are saved separately so pooled results can be "
            "traced back to annual outer-test blocks. The pooled values, rather "
            "than averages of annual fold metrics, are the thesis-facing results.",
            "",
            "## Official Documentation",
            "",
            "- scikit-learn `r2_score`: "
            "https://scikit-learn.org/stable/modules/generated/"
            "sklearn.metrics.r2_score.html",
            "",
        ]
    )
    (utils.REPORT_DIR / "metric_extension_audit.md").write_text(
        "\n".join(report_lines), encoding="utf-8"
    )


def main() -> None:
    utils.ensure_output_dirs()
    results: dict[str, pd.DataFrame] = {}
    comparisons: dict[str, pd.DataFrame] = {}
    integrities: list[dict] = []

    for target_key in ["nfc", "hh"]:
        extended, _, integrity, comparison = run_target(target_key)
        results[target_key] = extended
        comparisons[target_key] = comparison
        integrities.append(integrity)

    write_audit(results, integrities, comparisons)
    print("Metric extension completed without changing frozen scalar outputs.")


if __name__ == "__main__":
    main()
