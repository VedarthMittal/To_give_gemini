# Feature Comparison Audit

Generated: 2026-06-01T10:26:04.983683+00:00

## Scope

The extension refits the frozen scalar model specifications on data before 2025 and summarizes feature behaviour on the 2025 outer-test fold. Frozen 2025 hyperparameters are reused. These are post-hoc descriptive summaries, not causal estimates.

ElasticNet numeric coefficients are on the standardized training-fold scale. Country fixed-effect dummy coefficients remain indicator coefficients and are labelled accordingly. The separate average absolute linear contribution is `mean(abs(beta_j * x_j_scaled))` on 2025 rows.

XGBoost and LightGBM columns report mean absolute SHAP values. EBM columns report EBM global importance. Raw values are not directly interchangeable across explanation methods; normalized magnitudes are used only for a careful within-model visual comparison.

Correlated predictors can redistribute coefficients and attribution magnitudes. Interaction terms remain explicitly marked. None of the summaries should be described as a causal policy effect.

## Temporal Checks

| split | train_rows | evaluation_rows | train_end | evaluation_start | passed |
| --- | --- | --- | --- | --- | --- |
| feature_comparison_nfc_2025 | 5016 | 228 | 2024-12-01 | 2025-01-01 | True |
| feature_comparison_hh_2025 | 5016 | 228 | 2024-12-01 | 2025-01-01 | True |

## NFC Top Summaries

| model | measure | feature | feature_group | value | normalized_within_model_measure |
| --- | --- | --- | --- | --- | --- |
| EBM | ebm_global_importance | lending_rate_nfc_lag1 | lagged_predictor | 0.070478 | 0.181287 |
| EBM | ebm_global_importance | dlending_rate_nfc_lag1 | lagged_predictor | 0.059226 | 0.152345 |
| EBM | ebm_global_importance | is_zlb_era | other | 0.030224 | 0.077743 |
| EBM | ebm_global_importance | euribor_3m_lag1 | lagged_predictor | 0.028524 | 0.073371 |
| EBM | ebm_global_importance | dpolicy_rate | other | 0.023031 | 0.059241 |
| ElasticNet | mean_abs_linear_contribution | dlending_rate_nfc_lag1 | lagged_predictor | 0.059032 | 0.363508 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate_lag1 | lagged_predictor | 0.03289 | 0.202531 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate | other | 0.030803 | 0.189677 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate_lag2 | lagged_predictor | 0.025068 | 0.154366 |
| ElasticNet | mean_abs_linear_contribution | hicp_yoy_lag1 | lagged_predictor | 0.005422 | 0.033388 |
| LightGBM | mean_abs_shap | dlending_rate_nfc_lag1 | lagged_predictor | 0.044531 | 0.216883 |
| LightGBM | mean_abs_shap | dpolicy_rate_lag2 | lagged_predictor | 0.030683 | 0.149438 |
| LightGBM | mean_abs_shap | dpolicy_rate_lag1 | lagged_predictor | 0.026908 | 0.13105 |
| LightGBM | mean_abs_shap | lending_rate_nfc_lag1 | lagged_predictor | 0.017088 | 0.083224 |
| LightGBM | mean_abs_shap | dpolicy_rate | other | 0.012271 | 0.059764 |
| XGBoost | mean_abs_shap | dlending_rate_nfc_lag1 | lagged_predictor | 0.044116 | 0.238202 |
| XGBoost | mean_abs_shap | dpolicy_rate_lag2 | lagged_predictor | 0.031466 | 0.169898 |
| XGBoost | mean_abs_shap | dpolicy_rate_lag1 | lagged_predictor | 0.026372 | 0.142397 |
| XGBoost | mean_abs_shap | dpolicy_rate | other | 0.016265 | 0.087825 |
| XGBoost | mean_abs_shap | lending_rate_nfc_lag1 | lagged_predictor | 0.009912 | 0.05352 |

## HH Top Summaries

| model | measure | feature | feature_group | value | normalized_within_model_measure |
| --- | --- | --- | --- | --- | --- |
| EBM | ebm_global_importance | lending_rate_hh_lag1 | lagged_predictor | 0.030387 | 0.168091 |
| EBM | ebm_global_importance | euribor_3m_lag1 | lagged_predictor | 0.017303 | 0.095716 |
| EBM | ebm_global_importance | is_zlb_era | other | 0.015164 | 0.083883 |
| EBM | ebm_global_importance | hicp_yoy_lag1 | lagged_predictor | 0.014909 | 0.082472 |
| EBM | ebm_global_importance | policy_rate_lag1 | lagged_predictor | 0.012622 | 0.069822 |
| ElasticNet | mean_abs_linear_contribution | policy_rate_lag1 | lagged_predictor | 0.052888 | 0.215791 |
| ElasticNet | mean_abs_linear_contribution | euribor_3m_lag1 | lagged_predictor | 0.047888 | 0.195393 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate | other | 0.019262 | 0.078591 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate_lag1 | lagged_predictor | 0.017116 | 0.069838 |
| ElasticNet | mean_abs_linear_contribution | dpolicy_rate_lag3_x_hhi | interaction | 0.012954 | 0.052856 |
| LightGBM | mean_abs_shap | dpolicy_rate_lag2 | lagged_predictor | 0.008032 | 0.156948 |
| LightGBM | mean_abs_shap | hicp_yoy_lag1 | lagged_predictor | 0.007972 | 0.155779 |
| LightGBM | mean_abs_shap | dpolicy_rate_lag3 | lagged_predictor | 0.007927 | 0.154908 |
| LightGBM | mean_abs_shap | lending_rate_hh_lag1 | lagged_predictor | 0.006037 | 0.117964 |
| LightGBM | mean_abs_shap | dpolicy_rate_lag1 | lagged_predictor | 0.005556 | 0.108569 |
| XGBoost | mean_abs_shap | dpolicy_rate_lag2 | lagged_predictor | 0.006802 | 0.16886 |
| XGBoost | mean_abs_shap | dpolicy_rate_lag1 | lagged_predictor | 0.006348 | 0.157585 |
| XGBoost | mean_abs_shap | hicp_yoy_lag1 | lagged_predictor | 0.005876 | 0.145874 |
| XGBoost | mean_abs_shap | dpolicy_rate_lag3 | lagged_predictor | 0.004755 | 0.118038 |
| XGBoost | mean_abs_shap | gdp_growth | other | 0.003239 | 0.080414 |

## Outputs

- `outputs/tables/feature_comparison_nfc.csv`
- `outputs/tables/feature_comparison_hh.csv`
- `outputs/figures/feature_comparison_nfc.png`
- `outputs/figures/feature_comparison_hh.png`
- `outputs/figures/elasticnet_coefficient_vs_contribution_nfc.png`
- `outputs/figures/elasticnet_coefficient_vs_contribution_hh.png`
