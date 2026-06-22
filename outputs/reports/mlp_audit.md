# MLP Extension Audit

Generated: 2026-06-01T10:34:42.641495+00:00

## Design

This extension treats a shallow `sklearn.neural_network.MLPRegressor` as a robustness benchmark. The candidate architectures are `(16,)`, `(32,)`, and `(32, 16)`. They are intentionally small for the macro-panel sample.

For each outer year, architecture selection uses the three preceding chronological inner-validation years and seed `42`. The selected architecture is then refit with seeds `42`, `123`, and `2026`. Preprocessing is refit inside every training fold: median imputation, missing indicators, numeric standardization, and country encoding. `early_stopping=False`, so sklearn does not create a random internal validation split.

The action-window flag is used for scoring only and is absent from the feature allowlist. Complexity is not assumed to improve performance.

## Temporal Checks

Outer checks passed: `True`. Inner checks passed: `True`.

## Prediction Integrity

| label | rows | models | missing_required_values | non_finite_target_or_prediction | duplicate_model_rows |
| --- | --- | --- | --- | --- | --- |
| mlp predictions/nfc | 8778 | 3 | 0 | 0 | 0 |
| mlp predictions/hh | 8778 | 3 | 0 | 0 | 0 |

## Primary: Action Windows

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs | seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hh | MLP_seed_42 | action_window | 0.205113 | -1.057337 | -1.032458 | -1.798705 | 986 | 42 |
| hh | MLP_seed_123 | action_window | 0.225244 | -1.48098 | -1.450978 | -2.37501 | 986 | 123 |
| hh | MLP_seed_2026 | action_window | 0.241357 | -1.848648 | -1.814199 | -2.875168 | 986 | 2026 |
| nfc | MLP_seed_42 | action_window | 0.333007 | -0.156895 | -0.148359 | -0.334189 | 986 | 42 |
| nfc | MLP_seed_2026 | action_window | 0.417001 | -0.814103 | -0.800717 | -1.092114 | 986 | 2026 |
| nfc | MLP_seed_123 | action_window | 0.417397 | -0.817549 | -0.804138 | -1.096088 | 986 | 123 |

## Secondary: All Months

| target | model | scope | rmse | r2 | r2_os_vs_zero_change | r2_os_vs_policy_lag_fe_ols | n_obs | seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hh | MLP_seed_42 | all_months | 0.148846 | -0.910609 | -0.91057 | -1.272773 | 2926 | 42 |
| hh | MLP_seed_123 | all_months | 0.162325 | -1.272317 | -1.27227 | -1.703045 | 2926 | 123 |
| hh | MLP_seed_2026 | all_months | 0.169858 | -1.488103 | -1.488052 | -1.959734 | 2926 | 2026 |
| nfc | MLP_seed_42 | all_months | 0.275348 | -0.061353 | -0.061299 | -0.128953 | 2926 | 42 |
| nfc | MLP_seed_123 | all_months | 0.317953 | -0.415213 | -0.415141 | -0.505351 | 2926 | 123 |
| nfc | MLP_seed_2026 | all_months | 0.349028 | -0.705358 | -0.705271 | -0.813975 | 2926 | 2026 |

## Seed Stability

| target | scope | rmse_mean | rmse_std | rmse_min | rmse_max | r2_mean | r2_os_vs_zero_change_mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hh | action_window | 0.223905 | 0.018159 | 0.205113 | 0.241357 | -1.462322 | -1.432545 |
| hh | all_months | 0.160343 | 0.010645 | 0.148846 | 0.169858 | -1.223676 | -1.223631 |
| nfc | action_window | 0.389135 | 0.048609 | 0.333007 | 0.417397 | -0.596183 | -0.584405 |
| nfc | all_months | 0.31411 | 0.03699 | 0.275348 | 0.349028 | -0.393975 | -0.393904 |

## Fit Diagnostics

Architecture-trial convergence warnings: `0`. Final-fit convergence warnings: `0`.

A convergence warning does not by itself invalidate a fit, but it is recorded for transparency and is a reason to treat this model as a robustness benchmark rather than the thesis centrepiece.

## Official Documentation

- scikit-learn `MLPRegressor`: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html
