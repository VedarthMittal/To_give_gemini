# XGBoost Tuning Extension Audit

Generated: 2026-06-01T10:31:53.827721+00:00

## Design

This extension compares the frozen compact XGBoost grid with Optuna and MARSopt. Each optimizer sees only the three chronological inner-validation years for a given outer fold. Outer-test predictions are created only after parameter selection.

Optuna and MARSopt each receive an equal budget of `8` trials per target and outer fold, with seed `42` and the same search space. The compact grid has its historical three candidates and is a reference, not an equal-budget optimizer comparison.

MARSopt installed from the documented Python package and passed a small reproducible probe before this run. Public documentation confirms the package exists. Whether it was designed by the thesis supervisor remains a point for supervisor confirmation and is not claimed here.

## Temporal Checks

| split | train_rows | evaluation_rows | train_end | evaluation_start | passed |
| --- | --- | --- | --- | --- | --- |
| xgb_nfc_outer_2013 | 2280 | 204 | 2012-12-01 | 2013-01-01 | True |
| xgb_nfc_outer_2014 | 2508 | 215 | 2013-12-01 | 2014-01-01 | True |
| xgb_nfc_outer_2015 | 2736 | 227 | 2014-12-01 | 2015-01-01 | True |
| xgb_nfc_outer_2016 | 2964 | 228 | 2015-12-01 | 2016-01-01 | True |
| xgb_nfc_outer_2017 | 3192 | 228 | 2016-12-01 | 2017-01-01 | True |
| xgb_nfc_outer_2018 | 3420 | 228 | 2017-12-01 | 2018-01-01 | True |
| xgb_nfc_outer_2019 | 3648 | 228 | 2018-12-01 | 2019-01-01 | True |
| xgb_nfc_outer_2020 | 3876 | 228 | 2019-12-01 | 2020-01-01 | True |
| xgb_nfc_outer_2021 | 4104 | 228 | 2020-12-01 | 2021-01-01 | True |
| xgb_nfc_outer_2022 | 4332 | 228 | 2021-12-01 | 2022-01-01 | True |
| xgb_nfc_outer_2023 | 4560 | 228 | 2022-12-01 | 2023-01-01 | True |
| xgb_nfc_outer_2024 | 4788 | 228 | 2023-12-01 | 2024-01-01 | True |
| xgb_nfc_outer_2025 | 5016 | 228 | 2024-12-01 | 2025-01-01 | True |
| xgb_hh_outer_2013 | 2280 | 204 | 2012-12-01 | 2013-01-01 | True |
| xgb_hh_outer_2014 | 2508 | 215 | 2013-12-01 | 2014-01-01 | True |
| xgb_hh_outer_2015 | 2736 | 227 | 2014-12-01 | 2015-01-01 | True |
| xgb_hh_outer_2016 | 2964 | 228 | 2015-12-01 | 2016-01-01 | True |
| xgb_hh_outer_2017 | 3192 | 228 | 2016-12-01 | 2017-01-01 | True |
| xgb_hh_outer_2018 | 3420 | 228 | 2017-12-01 | 2018-01-01 | True |
| xgb_hh_outer_2019 | 3648 | 228 | 2018-12-01 | 2019-01-01 | True |
| xgb_hh_outer_2020 | 3876 | 228 | 2019-12-01 | 2020-01-01 | True |
| xgb_hh_outer_2021 | 4104 | 228 | 2020-12-01 | 2021-01-01 | True |
| xgb_hh_outer_2022 | 4332 | 228 | 2021-12-01 | 2022-01-01 | True |
| xgb_hh_outer_2023 | 4560 | 228 | 2022-12-01 | 2023-01-01 | True |
| xgb_hh_outer_2024 | 4788 | 228 | 2023-12-01 | 2024-01-01 | True |
| xgb_hh_outer_2025 | 5016 | 228 | 2024-12-01 | 2025-01-01 | True |

All outer checks passed: `True`. Inner-fold checks passed: `True`. Inner folds using the documented all-month fallback because they had too few action-window observations: `722`.

## Prediction Integrity

| label | rows | models | missing_required_values | non_finite_target_or_prediction | duplicate_model_rows |
| --- | --- | --- | --- | --- | --- |
| xgb tuning predictions/nfc | 8778 | 3 | 0 | 0 | 0 |
| xgb tuning predictions/hh | 8778 | 3 | 0 | 0 | 0 |

## Primary: Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | XGBoost_Optuna | action_window | 0.141294 | 0.023745 | 0.035551 | -0.328052 | 986 |
| hh | XGBoost_CompactGrid | action_window | 0.143786 | -0.011002 | 0.001224 | -0.37532 | 986 |
| hh | XGBoost_MARSopt | action_window | 0.147511 | -0.064068 | -0.0512 | -0.447508 | 986 |
| nfc | XGBoost_CompactGrid | action_window | 0.288275 | 0.133032 | 0.139429 | 0.000169 | 986 |
| nfc | XGBoost_MARSopt | action_window | 0.291069 | 0.116145 | 0.122667 | -0.019305 | 986 |
| nfc | XGBoost_Optuna | action_window | 0.291493 | 0.11357 | 0.120111 | -0.022275 | 986 |

## Secondary: All Months

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | XGBoost_Optuna | all_months | 0.106107 | 0.02908 | 0.0291 | -0.154962 | 2926 |
| hh | XGBoost_CompactGrid | all_months | 0.10739 | 0.005456 | 0.005477 | -0.183064 | 2926 |
| hh | XGBoost_MARSopt | all_months | 0.110065 | -0.044699 | -0.044677 | -0.242726 | 2926 |
| nfc | XGBoost_CompactGrid | all_months | 0.246665 | 0.148256 | 0.1483 | 0.094007 | 2926 |
| nfc | XGBoost_Optuna | all_months | 0.248226 | 0.137443 | 0.137488 | 0.082506 | 2926 |
| nfc | XGBoost_MARSopt | all_months | 0.248566 | 0.135074 | 0.135118 | 0.079985 | 2926 |

## Runtime Summary

| target | tuning_method | tuning_runtime_seconds | outer_fit_runtime_seconds |
| --- | --- | --- | --- |
| hh | CompactGrid | 12.203 | 1.367 |
| hh | MARSopt | 34.525 | 1.301 |
| hh | Optuna | 42.211 | 2.299 |
| nfc | CompactGrid | 12.608 | 1.553 |
| nfc | MARSopt | 36.828 | 1.699 |
| nfc | Optuna | 44.318 | 2.061 |

## Limitations

The eight-trial budget is intentionally restrained and suitable for a robustness extension, not for claiming that one optimizer is universally better. Results should be reported with the frozen scalar baseline and full trial tables available in the appendix.

Recorded trial rows: `494`. Recorded inner-fold rows: `1482`.

## Official Documentation

- Optuna `create_study`: https://optuna.readthedocs.io/en/stable/reference/generated/optuna.create_study.html
- MARSopt getting started: https://marsopt.readthedocs.io/en/latest/getting_started.html
