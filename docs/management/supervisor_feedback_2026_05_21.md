# Supervisor Feedback Follow-Up: Worked Thesis Examples

Date of supervision meeting: 2026-05-21

These examples translate the modeling mechanics into thesis-ready explanations.
They are descriptive examples of the prediction design. They do not establish a
causal effect of monetary policy on bank lending rates.

## 1. Netherlands January 2023 Target Calculation

The dependent variable is the month-to-month change in the lending rate,
expressed in percentage points (pp). For NFC lending in the Netherlands:

| Quantity | Value |
| --- | ---: |
| Netherlands NFC lending rate, December 2022 | 2.95% |
| Netherlands NFC lending rate, January 2023 | 3.08% |
| January 2023 target: 3.08 - 2.95 | +0.13 pp |

The target for January 2023 is therefore `+0.13 pp`. A positive value means that
the observed lending rate increased relative to the preceding month.

The meeting slides use an EBM prediction of `+0.311 pp` for the same row. The
prediction error, defined as predicted minus observed change, is:

`+0.311 - (+0.130) = +0.181 pp`

This example explains the unit of the model output and RMSE. It does not imply
that the ECB policy decision caused the full observed monthly change.

## 2. Intuitive Policy-Rate-Lag Example

Suppose the ECB policy rate increases by `+0.50 pp` in April.

| Feature | Month in which the April increase appears | Value |
| --- | --- | ---: |
| `dpolicy_rate` | April | +0.50 pp |
| `dpolicy_rate_lag1` | May | +0.50 pp |
| `dpolicy_rate_lag2` | June | +0.50 pp |
| `dpolicy_rate_lag3` | July | +0.50 pp |

The lag structure allows the model to represent the possibility that lending
rates adjust over several months. For example, a positive coefficient or a high
feature-attribution value for `dpolicy_rate_lag2` indicates that the policy-rate
change from two months earlier is useful for prediction, conditional on the
model specification and available predictors.

That statement must remain predictive rather than causal. The policy rate and
lending rates can move alongside other macro-financial developments, and
correlated predictors can complicate the interpretation of coefficients and
feature-attribution values.

## 3. Expanding-Window Out-of-Sample Timeline

For an outer test year such as 2023, the evaluation proceeds as follows:

| Stage | Dates used | Purpose |
| --- | --- | --- |
| Outer training data | Up to December 2022 | Fit information available before the 2023 test block |
| Inner validation fold 1 | Validate on 2020 after training on dates before 2020 | Compare candidate hyperparameters |
| Inner validation fold 2 | Validate on 2021 after training on dates before 2021 | Compare candidate hyperparameters |
| Inner validation fold 3 | Validate on 2022 after training on dates before 2022 | Compare candidate hyperparameters |
| Outer test block | January-December 2023 | Produce out-of-sample monthly predictions after selecting parameters |

The inner validation years are used only for hyperparameter selection. The 2023
outer-test outcomes are not inspected during that selection step. After the
parameters are selected, the model is refit using all available training rows up
to December 2022 and evaluated on the 2023 block.

The annual blocks contain one-month-ahead monthly predictions. For later months
inside the same test year, observed lagged values from earlier months are
available. The design should therefore not be described as a single fixed
twelve-month-ahead forecast made in January.

Action-window observations are the primary scoring sample. All-month results
are reported as a secondary robustness view. The action-window flag is never a
model predictor.

## 4. Final Extension Decisions

The frozen scalar pipeline remains unchanged. The final hardening pass adds a
controlled joint-output comparison that predicts NFC and household monthly
changes together while preserving chronological evaluation.

### Metric Policy

RMSE is the primary metric because the target is measured in percentage-point
changes and RMSE penalizes larger errors. Pooled `R^2` and
`R2_OS = 1 - MSE_model / MSE_ZeroChange` are supplementary. Results are shown
separately for NFC and household targets. Action-window results come first and
all-month results second.

### Controlled ElasticNet Comparison

| Target | Original scalar ElasticNet | Shared cross-target scalar | MultiTaskElasticNet | Target-scaled MultiTaskElasticNet |
| --- | ---: | ---: | ---: | ---: |
| NFC action-window RMSE | 0.267018 | 0.260253 | 0.259323 | 0.259576 |
| Household action-window RMSE | 0.135716 | 0.135640 | 0.119106 | 0.117681 |

The NFC improvement is incremental: removing the pre-specified interactions,
adding household histories, and fitting both targets jointly each help. For
households, cross-target predictors alone make little difference; the main gain
comes from joint estimation. Scaling both targets inside each training fold
slightly improves the household result and leaves NFC nearly unchanged.

These are predictive comparisons. They do not show that one feature or model
component causally changes monetary-policy pass-through.

### Main Thesis And Appendix

Main thesis:

1. Report the frozen scalar benchmark table.
2. Add the controlled ElasticNet ablation table.
3. Present unscaled `MultiTaskElasticNet` as the main joint extension.
4. Mention target-scaled `MultiTaskElasticNet` as a robustness check.

Appendix or robustness discussion:

1. Include full inner-fold tables and selected parameters.
2. Include Optuna-versus-MARSopt tuning details and runtimes.
3. Keep the scalar and joint MLP results as negative robustness findings.
4. Include the full coefficient, SHAP, and EBM feature-comparison tables.

## 5. Closed Data And Environment Reviews

The Malta September 2023 and Ireland September 2024 NFC changes are genuine
values in the downloaded ECB MIR source file, not parsing issues. The panel is
not corrected.

The project environment is locked in
`outputs/reproducibility/requirements-lock.txt`, with provenance notes in
`outputs/reports/reproducibility_environment_report.md`. The installed
environment contains `marsopt==0.2.0`, while public PyPI exposes `0.1.1`.
Official GitHub commit
`31af6f56c6c4801b48976ca983f0e50cfd9cf006` sets version `0.2.0`. Official
metadata names Samet Copur and Ilker Birbil; no broader authorship or
supervisory claim should be made without confirmation.
