# Modeling Extension Suite Audit

Generated: 2026-06-02T17:48:18.674790+00:00

## Executive Result

All requested extensions were implemented as separate scripts and output files. The frozen scalar pipeline and its historical CSV outputs were not overwritten. Every saved temporal check passed, and saved prediction tables contain no missing or non-finite target/prediction values.

The hardened ablation shows that the joint ElasticNet gains have different sources by target. For NFC, removing interactions, adding cross-target histories, and genuine joint estimation each contribute incrementally. For households, the material gain comes primarily from genuine joint estimation. Training-fold target scaling slightly improves households and leaves NFC essentially unchanged. The neural-network extensions remain negative robustness results.

A successful run is not proof that the implementation is bug-free. The checks below establish reproducibility, temporal ordering, row integrity, and consistency with the frozen scalar baseline.

## Frozen Scalar Baseline: Primary Action-Window Metrics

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
| nfc | ElasticNet | action_window | 0.267018 | 0.256176 | 0.261665 | 0.142186 | 986 |
| nfc | ECM_euribor | action_window | 0.278105 | 0.193124 | 0.199077 | 0.06947 | 986 |
| nfc | EBM | action_window | 0.280591 | 0.178634 | 0.184694 | 0.052759 | 986 |
| nfc | LightGBM | action_window | 0.283729 | 0.160162 | 0.166359 | 0.031457 | 986 |
| nfc | ECM_policy | action_window | 0.286575 | 0.143227 | 0.149549 | 0.011927 | 986 |
| nfc | XGBoost | action_window | 0.288275 | 0.133032 | 0.139429 | 0.000169 | 986 |
| nfc | PolicyLagFE_OLS | action_window | 0.2883 | 0.132885 | 0.139283 | 0.0 | 986 |
| nfc | ZeroChange | action_window | 0.310752 | -0.007434 | 0.0 | -0.161823 | 986 |

The metric extension reproduced historical scalar RMSE values to floating-point precision and added pooled `R^2`, `R2_OS` versus ZeroChange, and the labelled secondary `R2_OS` comparison versus `PolicyLagFE_OLS`.

## Joint ElasticNet Results: Primary Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | ScaledTargetMultiTaskElasticNet | action_window | 0.117681 | 0.32278 | 0.330969 | 0.078741 | 986 |
| hh | MultiTaskElasticNet | action_window | 0.119106 | 0.306275 | 0.314664 | 0.056289 | 986 |
| nfc | MultiTaskElasticNet | action_window | 0.259323 | 0.29843 | 0.303606 | 0.190914 | 986 |
| nfc | ScaledTargetMultiTaskElasticNet | action_window | 0.259576 | 0.297063 | 0.30225 | 0.189338 | 986 |

## ElasticNet Ablation Decomposition: Primary Action Windows

Negative RMSE changes indicate improvement. These are predictive comparisons, not causal decompositions of monetary-policy transmission.

| target | scope | model | comparison_step | rmse | rmse_change_vs_original_scalar | rmse_change_vs_previous_step |
| --- | --- | --- | --- | --- | --- | --- |
| nfc | action_window | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.267018 | 0.0 |  |
| nfc | action_window | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.262809 | -0.004209 | -0.004209 |
| nfc | action_window | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.260253 | -0.006765 | -0.002556 |
| nfc | action_window | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.259323 | -0.007695 | -0.00093 |
| nfc | action_window | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.259576 | -0.007442 | 0.000252 |
| hh | action_window | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.135716 | 0.0 |  |
| hh | action_window | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.135843 | 0.000127 | 0.000127 |
| hh | action_window | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.13564 | -7.6e-05 | -0.000204 |
| hh | action_window | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.119106 | -0.01661 | -0.016533 |
| hh | action_window | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.117681 | -0.018035 | -0.001425 |

## XGBoost Tuning Robustness: Best Method Per Target

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | XGBoost_Optuna | action_window | 0.141294 | 0.023745 | 0.035551 | -0.328052 | 986 |
| nfc | XGBoost_CompactGrid | action_window | 0.288275 | 0.133032 | 0.139429 | 0.000169 | 986 |

## Scalar MLP Robustness: Best Seed Per Target

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs | seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hh | MLP_seed_42 | action_window | 0.205113 | -1.057337 | -1.032458 | -1.798705 | 986 | 42 |
| nfc | MLP_seed_42 | action_window | 0.333007 | -0.156895 | -0.148359 | -0.334189 | 986 | 42 |

## Verification Checks

### Temporal Ordering

| table | rows | all_temporal_checks_passed |
| --- | --- | --- |
| xgb_tuning_temporal_checks.csv | 26 | True |
| xgb_tuning_inner_fold_results.csv | 1482 | True |
| mlp_temporal_checks.csv | 26 | True |
| mlp_inner_fold_results.csv | 234 | True |
| multioutput_temporal_checks.csv | 13 | True |
| multioutput_inner_fold_results.csv | 2574 | True |

### Prediction Integrity

| label | rows | models | missing_required_values | non_finite_target_or_prediction | duplicate_model_rows |
| --- | --- | --- | --- | --- | --- |
| xgb_tuning_predictions.csv/nfc | 8778 | 3 | 0 | 0 | 0 |
| xgb_tuning_predictions.csv/hh | 8778 | 3 | 0 | 0 | 0 |
| mlp_predictions.csv/nfc | 8778 | 3 | 0 | 0 | 0 |
| mlp_predictions.csv/hh | 8778 | 3 | 0 | 0 | 0 |
| multioutput_predictions.csv/nfc | 23408 | 8 | 0 | 0 | 0 |
| multioutput_predictions.csv/hh | 23408 | 8 | 0 | 0 | 0 |

### Frozen Scalar Manifest

| file | sha256 | last_modified |
| --- | --- | --- |
| model_predictions_nfc.csv | d4399d7403e46de7025dbaa1e886a1fca9a673f9c0884b359d6bc5a7d17110ca | 2026-05-18T19:26:53.791079+00:00 |
| model_predictions_hh.csv | 9f1099e15d3750d0e07b7d19cefde4fcaa15271934b2d83ccf04e9af8a713b51 | 2026-05-18T19:30:41.876089+00:00 |
| model_performance_nfc.csv | 77bed4da89d6d01d83056f23b5e50988b11f2b90efa28b2a752c7bbea1af8750 | 2026-05-18T19:26:53.792079+00:00 |
| model_performance_hh.csv | 843de5af6b80c5135298b28d868953b7dcb45b90057b5411a0b96746cfc8fa74 | 2026-05-18T19:30:41.877068+00:00 |
| model_hyperparameters.csv | c22ab7f9c10731ed92ea8b177c02306b36071f9abb6f06461060c5fc5b13315e | 2026-05-18T19:30:41.885022+00:00 |

### Feature Allowlist Checks

| table | rows | contains_is_action_window |
| --- | --- | --- |
| mlp_feature_allowlist.csv | 42 | False |
| multioutput_feature_allowlist.csv | 23 | False |
| multioutput_feature_allowlists.csv | 239 | False |

`is_action_window` is used for scoring only and is absent from the saved feature allowlists.

## Raw ECB Source Review

| country | review_month | raw_ecb_key | prior_month_level | review_month_level | next_month_level | panel_monthly_change | raw_obs_status | raw_obs_conf | review_outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MT | 2023-09 | MIR.M.MT.B.A2I.AM.R.A.2240.EUR.N | 6.05 | 4.09 | 5.18 | -1.96 | A | F | genuine_value_in_downloaded_ecb_mir_source |
| IE | 2024-09 | MIR.M.IE.B.A2I.AM.R.A.2240.EUR.N | 5.72 | 4.41 | 5.13 | -1.31 | A | F | genuine_value_in_downloaded_ecb_mir_source |

The Malta September 2023 and Ireland September 2024 NFC changes are present in the downloaded ECB MIR source levels and are not parsing errors. The processed panel remains unchanged.

## Main Thesis Versus Appendix

### Main Thesis

- Report RMSE as the primary metric for NFC and household targets separately, with pooled `R^2` and `R2_OS` versus ZeroChange as supplements.
- Present action-window results first and all-month results second.
- Keep the frozen scalar benchmark table as the main scalar comparison.
- Add the controlled ElasticNet ablation table. Report `MultiTaskElasticNet` as the main joint-output extension and the target-scaled variant as a robustness check. Both are genuine two-target estimators and improve both action-window RMSEs.
- Use the Netherlands January 2023, policy-lag, and expanding-window examples from `docs/management/supervisor_feedback_2026_05_21.md`.

### Appendix Or Robustness Discussion

- Place Optuna-versus-MARSopt trial details, runtimes, and fold tables in the appendix. The eight-trial budget is restrained and does not support a general optimizer-superiority claim.
- Keep scalar and joint MLP results as negative robustness findings. Complexity did not improve this relatively small macro-panel application.
- Place full ElasticNet-coefficient, linear-contribution, SHAP, and EBM tables in the appendix; use selected thesis-ready figures in the main text.
- Place the full multi-output inner-fold tables, target-scaler statistics, and joint-MLP seed diagnostics in the appendix.

## Uncertainties And Supervisor Confirmation

- The local environment contains `marsopt==0.2.0`, while the public PyPI page exposes `0.1.1`. The exact official source reference is GitHub commit `31af6f56c6c4801b48976ca983f0e50cfd9cf006`. The installed wheel has no `direct_url.json`, so its exact download origin is not recoverable from local metadata alone.
- Official package metadata names Samet Copur and Ilker Birbil. Do not state a broader authorship or supervisory claim beyond verified metadata.
- MARSopt `0.2.0` raised an integer-suggestion-path error during the first full run. The completed comparison uses documented categorical choices for discrete tree settings in both MARSopt and Optuna, then casts them to integers before XGBoost fitting.
- XGBoost native multi-output support remains experimental according to its official documentation and was not included.
- The Malta September 2023 and Ireland September 2024 NFC values remain outlying published observations. The raw-source review is closed without a panel correction.

## Reproducible Entry Points

- `src/models/run_metric_extension.py`
- `src/models/run_feature_comparison.py`
- `src/models/run_xgb_tuning_extension.py`
- `src/models/run_mlp_extension.py`
- `src/models/run_multioutput_extension.py`
- `src/models/run_extension_suite_audit.py`
- `src/models/run_environment_report.py`

Environment provenance: `outputs/reports/reproducibility_environment_report.md` and `outputs/reproducibility/requirements-lock.txt`.

## Official Documentation

- scikit-learn `r2_score`: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html
- scikit-learn `MLPRegressor`: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html
- scikit-learn `MultiTaskElasticNet`: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.MultiTaskElasticNet.html
- Optuna `create_study`: https://optuna.readthedocs.io/en/stable/reference/generated/optuna.create_study.html
- MARSopt getting started: https://marsopt.readthedocs.io/en/latest/getting_started.html
- XGBoost multiple outputs: https://xgboost.readthedocs.io/en/stable/tutorials/multioutput.html
