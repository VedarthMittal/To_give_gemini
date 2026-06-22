# Modeling Results Audit

Generated: 2026-05-18T21:44:07

## Bottom Line

The core modeling pipeline is internally consistent and does not show an obvious implementation-breaking bug from the audit checks performed here. However, no codebase should be described as 100% guaranteed bug-free. The safe position is that the current pipeline is credible enough to interpret, but still needs a small robustness and documentation pass before the results are written into the thesis.

The main empirical result is not that the models failed. It is that nonlinear ML does not dominate simpler linear/econometric baselines in this panel. For NFC rates, ElasticNet is best. For household rates, the simple policy-lag fixed-effect OLS is best, with ECM_euribor almost tied.

## NFC Overall Performance

| model | action_window_rmse | all_month_rmse | action_window_mae | all_month_mae | improvement_vs_zero_pct | delta_vs_best_action_rmse |
| --- | --- | --- | --- | --- | --- | --- |
| ZeroChange | 0.3108 | 0.2673 | 0.2247 | 0.1817 | 0.0 | 0.0437 |
| PolicyLagFE_OLS | 0.2883 | 0.2591 | 0.2001 | 0.1737 | 7.2252 | 0.0213 |
| ECM_policy | 0.2866 | 0.2558 | 0.1994 | 0.1744 | 7.7801 | 0.0196 |
| ECM_euribor | 0.2781 | 0.2515 | 0.1918 | 0.1704 | 10.5057 | 0.0111 |
| ElasticNet | 0.267 | 0.238 | 0.1871 | 0.1606 | 14.0736 | 0.0 |
| EBM | 0.2806 | 0.2454 | 0.2009 | 0.1698 | 9.7057 | 0.0136 |
| XGBoost | 0.2883 | 0.2467 | 0.2004 | 0.1666 | 7.233 | 0.0213 |
| LightGBM | 0.2837 | 0.2447 | 0.1992 | 0.1664 | 8.696 | 0.0167 |

## HH Overall Performance

| model | action_window_rmse | all_month_rmse | action_window_mae | all_month_mae | improvement_vs_zero_pct | delta_vs_best_action_rmse |
| --- | --- | --- | --- | --- | --- | --- |
| ZeroChange | 0.1439 | 0.1077 | 0.1011 | 0.0701 | 0.0 | 0.0213 |
| PolicyLagFE_OLS | 0.1226 | 0.0987 | 0.0876 | 0.0658 | 14.7818 | 0.0 |
| ECM_policy | 0.1263 | 0.1014 | 0.0904 | 0.0681 | 12.1883 | 0.0037 |
| ECM_euribor | 0.1235 | 0.1001 | 0.0879 | 0.0674 | 14.1891 | 0.0009 |
| ElasticNet | 0.1357 | 0.1045 | 0.0915 | 0.0674 | 5.6704 | 0.0131 |
| EBM | 0.1376 | 0.1066 | 0.0994 | 0.0716 | 4.3783 | 0.015 |
| XGBoost | 0.1438 | 0.1074 | 0.094 | 0.0673 | 0.0612 | 0.0212 |
| LightGBM | 0.1462 | 0.108 | 0.0961 | 0.0679 | -1.5826 | 0.0235 |

## Consistency Checks Passed

| target | prediction_rows | duplicate_model_country_date_rows | missing_predictions | nonfinite_predictions | same_rows_per_model | rows_per_model | same_action_rows_per_model | action_rows_per_model | max_metric_recompute_diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfc | 23408 | 0 | 0 | 0 | True | 2926 | True | 986 | 0.0 |
| hh | 23408 | 0 | 0 | 0 | True | 2926 | True | 986 | 0.0 |

Additional checks:

- Hyperparameter rows: 208; expected rows: 208.
- Tuned model rows with missing inner-validation RMSE: 0.
- Feature set rows containing `is_action_window`: 0.
- Feature set rows containing raw unlagged target rate levels: 0.
- `python -m py_compile src/models/run_modeling_pipeline.py` passed.

## NFC Regime/Period Pattern

| model | early_policy_actions_2013_2016 | easing_2024_2025 | quiet_zlb_2017_2021 | tightening_2022_2023 |
| --- | --- | --- | --- | --- |
| ZeroChange | 0.2777 | 0.2752 |  | 0.3713 |
| PolicyLagFE_OLS | 0.277 | 0.2585 |  | 0.3258 |
| ECM_policy | 0.2677 | 0.2529 |  | 0.3336 |
| ECM_euribor | 0.267 | 0.2512 |  | 0.313 |
| ElasticNet | 0.2519 | 0.2359 |  | 0.3086 |
| EBM | 0.2594 | 0.2414 |  | 0.3335 |
| XGBoost | 0.2624 | 0.2421 |  | 0.3502 |
| LightGBM | 0.2574 | 0.2437 |  | 0.3414 |

## HH Regime/Period Pattern

| model | early_policy_actions_2013_2016 | easing_2024_2025 | quiet_zlb_2017_2021 | tightening_2022_2023 |
| --- | --- | --- | --- | --- |
| ZeroChange | 0.1045 | 0.1175 |  | 0.1946 |
| PolicyLagFE_OLS | 0.1051 | 0.1102 |  | 0.1487 |
| ECM_policy | 0.1037 | 0.1086 |  | 0.16 |
| ECM_euribor | 0.1054 | 0.1068 |  | 0.1531 |
| ElasticNet | 0.1069 | 0.1058 |  | 0.1816 |
| EBM | 0.1134 | 0.113 |  | 0.1775 |
| XGBoost | 0.1048 | 0.1089 |  | 0.1992 |
| LightGBM | 0.1041 | 0.1084 |  | 0.2051 |

## NFC Largest Absolute Prediction Errors

| model | country | date | is_action_window | y_true | y_pred | error | abs_error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ECM_policy | MT | 2023-09 | 1 | -1.96 | 0.2645 | 2.2245 | 2.2245 |
| ECM_euribor | MT | 2023-09 | 1 | -1.96 | 0.1605 | 2.1205 | 2.1205 |
| PolicyLagFE_OLS | MT | 2023-09 | 1 | -1.96 | 0.091 | 2.051 | 2.051 |
| EBM | MT | 2023-09 | 1 | -1.96 | 0.0314 | 1.9914 | 1.9914 |
| XGBoost | MT | 2023-09 | 1 | -1.96 | 0.0304 | 1.9904 | 1.9904 |
| ZeroChange | MT | 2023-09 | 1 | -1.96 | 0.0 | 1.96 | 1.96 |
| LightGBM | MT | 2023-09 | 1 | -1.96 | -0.0357 | 1.9243 | 1.9243 |
| ElasticNet | MT | 2023-09 | 1 | -1.96 | -0.0693 | 1.8907 | 1.8907 |
| ElasticNet | IE | 2024-09 | 1 | -1.31 | 0.1118 | 1.4218 | 1.4218 |
| EBM | IE | 2024-09 | 1 | -1.31 | 0.0785 | 1.3885 | 1.3885 |
| XGBoost | IE | 2024-09 | 1 | -1.31 | 0.0518 | 1.3618 | 1.3618 |
| PolicyLagFE_OLS | GR | 2018-11 | 0 | -1.35 | 0.0049 | 1.3549 | 1.3549 |

## HH Largest Absolute Prediction Errors

| model | country | date | is_action_window | y_true | y_pred | error | abs_error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EBM | NL | 2025-02 | 1 | 0.59 | -0.2745 | -0.8645 | 0.8645 |
| XGBoost | LT | 2022-09 | 1 | 0.69 | -0.0685 | -0.7585 | 0.7585 |
| LightGBM | LT | 2022-09 | 1 | 0.69 | -0.044 | -0.734 | 0.734 |
| LightGBM | FI | 2022-09 | 1 | 0.69 | -0.0316 | -0.7216 | 0.7216 |
| ZeroChange | NL | 2025-01 | 1 | -0.72 | 0.0 | 0.72 | 0.72 |
| XGBoost | FI | 2022-09 | 1 | 0.69 | -0.03 | -0.72 | 0.72 |
| XGBoost | NL | 2025-02 | 1 | 0.59 | -0.1292 | -0.7192 | 0.7192 |
| ElasticNet | LT | 2022-09 | 1 | 0.69 | -0.0145 | -0.7045 | 0.7045 |
| ElasticNet | FI | 2022-09 | 1 | 0.69 | -0.0145 | -0.7045 | 0.7045 |
| XGBoost | NL | 2025-01 | 1 | -0.72 | -0.0169 | 0.7031 | 0.7031 |
| LightGBM | NL | 2025-01 | 1 | -0.72 | -0.0281 | 0.6919 | 0.6919 |
| ZeroChange | LT | 2022-09 | 1 | 0.69 | 0.0 | -0.69 | 0.69 |

## Important Cautions

1. The pipeline is credible, but not mathematically guaranteed bug-free. The correct claim is that the main leakage and consistency checks passed.
2. The annual test folds are best described as one-month-ahead monthly prediction within annual out-of-sample blocks. Later months in a test year can use already-observed lagged values from earlier months of that same test year. This is normal for monthly forecasting, but it should be stated clearly.
3. Many inner-validation years contain zero action-window observations, especially during the quiet ZLB period. The pipeline falls back to all-month RMSE in those cases. This is defensible, but it weakens action-window-specific hyperparameter tuning for some folds.
4. SHAP and EBM figures currently explain the final 2025 fold models, not a pooled model over every out-of-sample fold. This is usable, but the thesis wording must say so or the code should be extended to save pooled interpretation summaries.
5. The hyperparameter grids are intentionally compact. Before making a strong claim that nonlinear ML cannot beat linear baselines, run one robustness pass with a wider but still controlled grid or explicitly describe the current grid as conservative.
6. NFC errors are influenced by large country-month jumps, especially Malta in 2023-09 and Ireland in 2024-09. These should be checked against raw ECB MIR series before final writing.
7. Old EDA tables and figures were created before the final panel repair and should be regenerated if they are used in the thesis.

## Thesis-Safe Interpretation

A defensible result statement is:

```text
In the corrected pseudo-out-of-sample evaluation, nonlinear ML models do not uniformly outperform linear and error-correction baselines. For NFC lending rates, ElasticNet achieves the lowest action-window RMSE, suggesting that regularized linear structure captures the strongest stable predictive signal. For household rates, a simple policy-lag fixed-effect OLS baseline performs best, with ECM_euribor very close. EBM and SHAP are therefore used mainly to interpret model behavior, not to claim that nonlinear ML dominates.
```