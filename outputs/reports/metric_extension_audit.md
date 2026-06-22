# Metric Extension Audit

Generated: 2026-06-01T18:21:41.296079+00:00

## Purpose

This extension recalculates thesis-facing metrics from the frozen scalar prediction files. It does not retrain models and does not overwrite the historical baseline tables.

RMSE is the primary metric. Standard pooled R-squared is calculated on exactly the same evaluation rows as RMSE. `r2_os_vs_zero_change` is `1 - MSE_model / MSE_ZeroChange`. `r2_os_vs_policy_lag_fe_ols` is a labelled secondary comparison.

## Integrity Checks

| label | rows | models | missing_required_values | non_finite_target_or_prediction | duplicate_model_rows |
| --- | --- | --- | --- | --- | --- |
| frozen scalar predictions/nfc | 23408 | 8 | 0 | 0 | 0 |
| frozen scalar predictions/hh | 23408 | 8 | 0 | 0 | 0 |

## NFC

### Primary: Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nfc | ElasticNet | action_window | 0.267018 | 0.256176 | 0.261665 | 0.142186 | 986 |
| nfc | ECM_euribor | action_window | 0.278105 | 0.193124 | 0.199077 | 0.06947 | 986 |
| nfc | EBM | action_window | 0.280591 | 0.178634 | 0.184694 | 0.052759 | 986 |
| nfc | LightGBM | action_window | 0.283729 | 0.160162 | 0.166359 | 0.031457 | 986 |
| nfc | ECM_policy | action_window | 0.286575 | 0.143227 | 0.149549 | 0.011927 | 986 |
| nfc | XGBoost | action_window | 0.288275 | 0.133032 | 0.139429 | 0.000169 | 986 |
| nfc | PolicyLagFE_OLS | action_window | 0.2883 | 0.132885 | 0.139283 | 0.0 | 986 |
| nfc | ZeroChange | action_window | 0.310752 | -0.007434 | 0.0 | -0.161823 | 986 |

### Secondary: All Months

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nfc | ElasticNet | all_months | 0.238007 | 0.207 | 0.20704 | 0.156492 | 2926 |
| nfc | LightGBM | all_months | 0.244668 | 0.161992 | 0.162034 | 0.108617 | 2926 |
| nfc | EBM | all_months | 0.245431 | 0.156754 | 0.156797 | 0.103046 | 2926 |
| nfc | XGBoost | all_months | 0.246665 | 0.148256 | 0.1483 | 0.094007 | 2926 |
| nfc | ECM_euribor | all_months | 0.251537 | 0.114277 | 0.114322 | 0.057863 | 2926 |
| nfc | ECM_policy | all_months | 0.25576 | 0.084283 | 0.08433 | 0.025959 | 2926 |
| nfc | PolicyLagFE_OLS | all_months | 0.259146 | 0.059878 | 0.059926 | 0.0 | 2926 |
| nfc | ZeroChange | all_months | 0.267278 | -5.1e-05 | 0.0 | -0.063746 | 2926 |

Maximum absolute RMSE difference versus the historical scalar performance table: `1.11022302463e-16`.

## HH

### Primary: Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | PolicyLagFE_OLS | action_window | 0.122607 | 0.264897 | 0.273786 | 0.0 | 986 |
| hh | ECM_euribor | action_window | 0.12346 | 0.254635 | 0.263649 | -0.01396 | 986 |
| hh | ECM_policy | action_window | 0.126338 | 0.219472 | 0.228911 | -0.061794 | 986 |
| hh | ElasticNet | action_window | 0.135716 | 0.099301 | 0.110193 | -0.225269 | 986 |
| hh | EBM | action_window | 0.137575 | 0.074456 | 0.085649 | -0.259067 | 986 |
| hh | XGBoost | action_window | 0.143786 | -0.011002 | 0.001224 | -0.37532 | 986 |
| hh | ZeroChange | action_window | 0.143874 | -0.012241 | 0.0 | -0.377005 | 986 |
| hh | LightGBM | action_window | 0.146151 | -0.044533 | -0.031902 | -0.420934 | 986 |

### Secondary: All Months

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | PolicyLagFE_OLS | all_months | 0.098732 | 0.159349 | 0.159366 | 0.0 | 2926 |
| hh | ECM_euribor | all_months | 0.100135 | 0.135296 | 0.135314 | -0.028613 | 2926 |
| hh | ECM_policy | all_months | 0.10142 | 0.112963 | 0.112981 | -0.055179 | 2926 |
| hh | ElasticNet | all_months | 0.104485 | 0.05854 | 0.05856 | -0.119917 | 2926 |
| hh | EBM | all_months | 0.106583 | 0.020356 | 0.020376 | -0.16534 | 2926 |
| hh | XGBoost | all_months | 0.10739 | 0.005456 | 0.005477 | -0.183064 | 2926 |
| hh | ZeroChange | all_months | 0.107685 | -2.1e-05 | 0.0 | -0.189579 | 2926 |
| hh | LightGBM | all_months | 0.108024 | -0.006318 | -0.006297 | -0.19707 | 2926 |

Maximum absolute RMSE difference versus the historical scalar performance table: `8.32667268469e-17`.

## Verification Result

Frozen-RMSE reproduction passed. Maximum absolute difference: `1.11022302463e-16`.

Fold-level values are saved separately so pooled results can be traced back to annual outer-test blocks. The pooled values, rather than averages of annual fold metrics, are the thesis-facing results.

## Official Documentation

- scikit-learn `r2_score`: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html
