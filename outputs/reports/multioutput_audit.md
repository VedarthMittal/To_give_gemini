# Multi-Output Extension Audit

Generated: 2026-06-01T18:17:26.118783+00:00

## Design

This extension compares controlled scalar ElasticNet ablations with NFC and household monthly lending-rate changes predicted jointly as a two-value target. The genuinely joint estimators are `MultiTaskElasticNet`, a target-scaled `MultiTaskElasticNet` robustness variant, and a native two-output `MLPRegressor`.

The shared explicit allowlist contains lagged policy, market, macro, concentration, and both dependent-variable history features. Fold-specific imputation, missing indicators, standardization, and country encoding are fit on training rows only. The action-window flag is used only for scoring.

Every ElasticNet comparison uses the same alpha/l1-ratio grid, chronological outer folds, three inner validation years, fold-specific preprocessing, and scoring rules. Scalar ablations are fitted separately for each target on the same joint-eligible rows. Joint-model parameter selection minimizes the mean of the two target-specific inner-fold RMSE values. Target-specific metrics remain primary because an aggregate can hide weak performance for one target.

Both targets are percentage-point changes, but NFC changes have higher variance than household changes. `ScaledTargetMultiTaskElasticNet` standardizes each target using training-fold statistics only, fits the joint estimator on scaled targets, and inverse-transforms predictions before scoring. It tests whether unequal target variability materially affects the conclusion.

XGBoost multi-output regression was not added. Its official documentation describes multi-output support as work in progress. `MultiOutputRegressor(XGBoost)` was also not used because it fits separate target estimators internally and is not evidence of genuine joint learning.

## Temporal Checks

Outer checks passed: `True`. Inner checks passed: `True`.

## Prediction Integrity

| label | rows | models | missing_required_values | non_finite_target_or_prediction | duplicate_model_rows |
| --- | --- | --- | --- | --- | --- |
| multioutput predictions/nfc | 23408 | 8 | 0 | 0 | 0 |
| multioutput predictions/hh | 23408 | 8 | 0 | 0 | 0 |

## Primary Target-Specific Results: Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | ScaledTargetMultiTaskElasticNet | action_window | 0.117681 | 0.32278 | 0.330969 | 0.078741 | 986 |
| hh | MultiTaskElasticNet | action_window | 0.119106 | 0.306275 | 0.314664 | 0.056289 | 986 |
| hh | SharedCrossTargetBaseElasticNet | action_window | 0.13564 | 0.100312 | 0.111192 | -0.223893 | 986 |
| hh | OriginalScalarElasticNet | action_window | 0.135716 | 0.099301 | 0.110193 | -0.225269 | 986 |
| hh | OwnTargetBaseElasticNet | action_window | 0.135843 | 0.097608 | 0.10852 | -0.227572 | 986 |
| hh | JointMLP_seed_2026 | action_window | 0.157336 | -0.210519 | -0.195881 | -0.646734 | 986 |
| hh | JointMLP_seed_42 | action_window | 0.18617 | -0.694879 | -0.674383 | -1.305634 | 986 |
| hh | JointMLP_seed_123 | action_window | 0.199362 | -0.943589 | -0.920085 | -1.643968 | 986 |
| nfc | MultiTaskElasticNet | action_window | 0.259323 | 0.29843 | 0.303606 | 0.190914 | 986 |
| nfc | ScaledTargetMultiTaskElasticNet | action_window | 0.259576 | 0.297063 | 0.30225 | 0.189338 | 986 |
| nfc | SharedCrossTargetBaseElasticNet | action_window | 0.260253 | 0.29339 | 0.298604 | 0.185103 | 986 |
| nfc | OwnTargetBaseElasticNet | action_window | 0.262809 | 0.279441 | 0.284758 | 0.169016 | 986 |
| nfc | OriginalScalarElasticNet | action_window | 0.267018 | 0.256176 | 0.261665 | 0.142186 | 986 |
| nfc | JointMLP_seed_123 | action_window | 0.304534 | 0.032478 | 0.039617 | -0.115794 | 986 |
| nfc | JointMLP_seed_42 | action_window | 0.317437 | -0.051241 | -0.043484 | -0.212343 | 986 |
| nfc | JointMLP_seed_2026 | action_window | 0.361141 | -0.360635 | -0.350595 | -0.569152 | 986 |

## Secondary Target-Specific Results: All Months

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | ScaledTargetMultiTaskElasticNet | all_months | 0.096458 | 0.197628 | 0.197645 | 0.045535 | 2926 |
| hh | MultiTaskElasticNet | all_months | 0.097114 | 0.186683 | 0.1867 | 0.032515 | 2926 |
| hh | SharedCrossTargetBaseElasticNet | all_months | 0.104456 | 0.059052 | 0.059071 | -0.119309 | 2926 |
| hh | OriginalScalarElasticNet | all_months | 0.104485 | 0.05854 | 0.05856 | -0.119917 | 2926 |
| hh | OwnTargetBaseElasticNet | all_months | 0.10454 | 0.057548 | 0.057567 | -0.121098 | 2926 |
| hh | JointMLP_seed_2026 | all_months | 0.122242 | -0.288653 | -0.288626 | -0.532922 | 2926 |
| hh | JointMLP_seed_42 | all_months | 0.141036 | -0.715357 | -0.715321 | -1.04051 | 2926 |
| hh | JointMLP_seed_123 | all_months | 0.152178 | -0.997105 | -0.997063 | -1.375665 | 2926 |
| nfc | MultiTaskElasticNet | all_months | 0.234672 | 0.229066 | 0.229105 | 0.179964 | 2926 |
| nfc | ScaledTargetMultiTaskElasticNet | all_months | 0.234771 | 0.228413 | 0.228452 | 0.179269 | 2926 |
| nfc | SharedCrossTargetBaseElasticNet | all_months | 0.235279 | 0.225073 | 0.225113 | 0.175717 | 2926 |
| nfc | OwnTargetBaseElasticNet | all_months | 0.236766 | 0.215243 | 0.215283 | 0.16526 | 2926 |
| nfc | OriginalScalarElasticNet | all_months | 0.238007 | 0.207 | 0.20704 | 0.156492 | 2926 |
| nfc | JointMLP_seed_123 | all_months | 0.263493 | 0.028075 | 0.028124 | -0.033829 | 2926 |
| nfc | JointMLP_seed_42 | all_months | 0.265508 | 0.013152 | 0.013202 | -0.049702 | 2926 |
| nfc | JointMLP_seed_2026 | all_months | 0.290094 | -0.178074 | -0.178014 | -0.253107 | 2926 |

## Secondary Aggregate

| model | scope | mean_target_rmse | mean_target_r2 | mean_target_r2_os_vs_zero_change | n_targets |
| --- | --- | --- | --- | --- | --- |
| ScaledTargetMultiTaskElasticNet | action_window | 0.188628 | 0.309921 | 0.316609 | 2 |
| MultiTaskElasticNet | action_window | 0.189215 | 0.302352 | 0.309135 | 2 |
| SharedCrossTargetBaseElasticNet | action_window | 0.197946 | 0.196851 | 0.204898 | 2 |
| OwnTargetBaseElasticNet | action_window | 0.199326 | 0.188525 | 0.196639 | 2 |
| OriginalScalarElasticNet | action_window | 0.201367 | 0.177739 | 0.185929 | 2 |
| JointMLP_seed_42 | action_window | 0.251803 | -0.37306 | -0.358933 | 2 |
| JointMLP_seed_123 | action_window | 0.251948 | -0.455555 | -0.440234 | 2 |
| JointMLP_seed_2026 | action_window | 0.259238 | -0.285577 | -0.273238 | 2 |
| ScaledTargetMultiTaskElasticNet | all_months | 0.165615 | 0.213021 | 0.213049 | 2 |
| MultiTaskElasticNet | all_months | 0.165893 | 0.207874 | 0.207903 | 2 |
| SharedCrossTargetBaseElasticNet | all_months | 0.169868 | 0.142062 | 0.142092 | 2 |
| OwnTargetBaseElasticNet | all_months | 0.170653 | 0.136395 | 0.136425 | 2 |
| OriginalScalarElasticNet | all_months | 0.171246 | 0.13277 | 0.1328 | 2 |
| JointMLP_seed_42 | all_months | 0.203272 | -0.351102 | -0.35106 | 2 |
| JointMLP_seed_2026 | all_months | 0.206168 | -0.233363 | -0.23332 | 2 |
| JointMLP_seed_123 | all_months | 0.207836 | -0.484515 | -0.48447 | 2 |

## ElasticNet Ablation Decomposition

Negative RMSE changes indicate improvement. The cross-target-predictor step compares separate scalar estimators under different feature sets. The joint-estimation step holds the shared feature allowlist fixed and changes separate scalar estimation to genuine joint estimation.

| target | scope | model | comparison_step | rmse | rmse_change_vs_original_scalar | rmse_change_vs_previous_step |
| --- | --- | --- | --- | --- | --- | --- |
| nfc | action_window | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.267018 | 0.0 |  |
| nfc | action_window | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.262809 | -0.004209 | -0.004209 |
| nfc | action_window | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.260253 | -0.006765 | -0.002556 |
| nfc | action_window | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.259323 | -0.007695 | -0.00093 |
| nfc | action_window | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.259576 | -0.007442 | 0.000252 |
| nfc | all_months | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.238007 | 0.0 |  |
| nfc | all_months | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.236766 | -0.00124 | -0.00124 |
| nfc | all_months | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.235279 | -0.002728 | -0.001488 |
| nfc | all_months | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.234672 | -0.003335 | -0.000607 |
| nfc | all_months | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.234771 | -0.003235 | 9.9e-05 |
| hh | action_window | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.135716 | 0.0 |  |
| hh | action_window | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.135843 | 0.000127 | 0.000127 |
| hh | action_window | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.13564 | -7.6e-05 | -0.000204 |
| hh | action_window | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.119106 | -0.01661 | -0.016533 |
| hh | action_window | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.117681 | -0.018035 | -0.001425 |
| hh | all_months | OriginalScalarElasticNet | Original scalar ElasticNet with own-target interactions | 0.104485 | 0.0 |  |
| hh | all_months | OwnTargetBaseElasticNet | Remove pre-specified interactions | 0.10454 | 5.5e-05 | 5.5e-05 |
| hh | all_months | SharedCrossTargetBaseElasticNet | Add cross-target lagged histories to scalar model | 0.104456 | -2.8e-05 | -8.3e-05 |
| hh | all_months | MultiTaskElasticNet | Replace separate scalar fits with genuine joint estimation | 0.097114 | -0.007371 | -0.007342 |
| hh | all_months | ScaledTargetMultiTaskElasticNet | Scale both targets inside each training fold | 0.096458 | -0.008026 | -0.000656 |

These comparisons describe predictive performance. They do not identify causal transmission channels.

## Joint MLP Seed Stability

| target | scope | rmse_mean | rmse_std | rmse_min | rmse_max |
| --- | --- | --- | --- | --- | --- |
| hh | action_window | 0.180956 | 0.021493 | 0.157336 | 0.199362 |
| hh | all_months | 0.138485 | 0.01513 | 0.122242 | 0.152178 |
| nfc | action_window | 0.327704 | 0.029667 | 0.304534 | 0.361141 |
| nfc | all_months | 0.273032 | 0.014811 | 0.263493 | 0.290094 |

## Fit Diagnostics

Trial convergence warnings: `0`. Final-fit convergence warnings: `0`.

## Official Documentation

- scikit-learn `MultiTaskElasticNet`: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.MultiTaskElasticNet.html
- scikit-learn `MLPRegressor`: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html
- XGBoost multiple outputs: https://xgboost.readthedocs.io/en/stable/tutorials/multioutput.html
