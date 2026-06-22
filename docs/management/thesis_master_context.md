# Master Thesis Context and Data Blueprint

**Last updated:** 2026-06-02

This file is the high-level context document for the thesis. The detailed modeling contract is now in `docs/management/methodology_execution_plan.md`.

---

## General Information

| Field | Value |
| --- | --- |
| Author | Vedarth Mittal |
| Student number | 14167339 |
| Programme | MSc Data Science and Business Analytics, University of Amsterdam |
| Thesis title | Nonlinear Interest Rate Pass-Through in the Euro Area: A Machine Learning Approach |
| Supervisor | Prof. Dr. S.I. (Ilker) Birbil |

---

## Thesis Positioning

The ECB sets a common policy rate for the euro area, but bank lending rates do not adjust uniformly across countries or borrower types. The pass-through from policy rates to bank lending rates can be delayed, incomplete, and heterogeneous because countries differ in macroeconomic conditions, banking-sector structure, sovereign risk, and banking balance-sheet health.

Traditional pass-through studies often use linear econometric models, especially error-correction models, to estimate the adjustment of retail bank rates to policy or market reference rates. This thesis keeps that literature as the econometric benchmark, but asks a predictive data science question:

```text
Can nonlinear machine learning models improve out-of-sample prediction of bank lending-rate adjustments, and how do these trained models use observable policy, macroeconomic, and banking variables?
```

The thesis is not a causal identification study. It does not estimate the structural causal effect of ECB policy on bank lending rates. Instead, it evaluates predictive performance and interprets model behavior.

---

## Research Questions

### Primary Research Question

Can nonlinear machine learning models improve pseudo-out-of-sample prediction of euro-area bank lending-rate adjustments following ECB policy-rate changes, compared with linear and econometric baselines, and what observable features shape the predictive behavior of these models?

### Subquestions

1. **Predictive performance:** Do nonlinear ML models reduce out-of-sample prediction error for monthly bank lending-rate changes, especially during ECB policy action windows?
2. **Model interpretation:** Which policy, macroeconomic, banking-sector, and regime variables are most important for the trained models' predictions?

### Targets

The main target is the monthly change in NFC lending rates:

```text
dlending_rate_nfc = lending_rate_nfc(t) - lending_rate_nfc(t-1)
```

The household lending-rate change is a parallel secondary target:

```text
dlending_rate_hh = lending_rate_hh(t) - lending_rate_hh(t-1)
```

NFC lending rates remain the main thesis focus. Household rates are used for comparison and robustness.

---

## Methodological Spine

The modeling methodology is locked in `docs/management/methodology_execution_plan.md`. The final implementation should follow that document rather than the older exploratory notebooks.

The final model suite is:

| Order | Model | Role |
| ---: | --- | --- |
| 1 | `ZeroChange` | Naive baseline: predict no monthly lending-rate change. |
| 2 | `PolicyLagFE_OLS` | Simple country fixed-effect policy-lag baseline. |
| 3 | `ECM_policy` | Main Kok Sorensen and Werner-style ECM benchmark using ECB policy rate. |
| 4 | `ECM_euribor` | Robustness ECM closer to market-rate pass-through literature. |
| 5 | `ElasticNet` | Regularized linear ML benchmark. |
| 6 | `EBM` | Main glass-box nonlinear ML model. |
| 7 | `XGBoost` | Black-box boosted-tree benchmark. |
| 8 | `LightGBM` | Alternative boosted-tree benchmark. |

### Kok Sorensen and Werner Benchmark

Yes, the thesis uses the model family associated with Kok Sorensen and Werner (2006): a panel error-correction framework for interest-rate pass-through. It is used as an econometric benchmark, not as the only model.

Important adaptation:

| ECM Variant | Reference Rate | Purpose |
| --- | --- | --- |
| `ECM_policy` | ECB `policy_rate` | Main benchmark aligned with the thesis question. |
| `ECM_euribor` | `euribor_3m` | Robustness benchmark closer to the original market-rate pass-through tradition. |

The ECM must be estimated inside each expanding-window training fold. The error-correction term must not be estimated once on the full sample because that would leak future information into earlier test years.

---

## Evaluation Design

The thesis uses pseudo-out-of-sample expanding-window evaluation.

Out-of-sample means the model predicts future observations that were not used for training. For this thesis, the final annual folds are:

| Fold | Train Period | Test Period |
| ---: | --- | --- |
| 1 | 2003-01 to 2012-12 | 2013 |
| 2 | 2003-01 to 2013-12 | 2014 |
| 3 | 2003-01 to 2014-12 | 2015 |
| ... | ... | ... |
| 13 | 2003-01 to 2024-12 | 2025 |

The primary metric is action-window RMSE, where action windows are months in which the ECB policy rate changes plus the following three months. All-month RMSE is reported as a secondary view so that general performance remains visible. Pooled `R^2` and benchmark-relative `R2_OS = 1 - MSE_model / MSE_ZeroChange` are supplementary. New thesis-facing outputs do not report MAE.

Hyperparameters must be selected inside each outer training window using date-based inner validation. A generic row-order `TimeSeriesSplit` over country-stacked panel rows is not sufficient.

---

## Final Extension Decisions

The scalar pipeline is frozen and remains the main scalar benchmark. Separate
audited extensions test interpretation, alternative XGBoost tuning, shallow
neural networks, and joint two-target prediction.

### Joint ElasticNet Hardening

The final multi-output extension compares:

| Model | Role |
| --- | --- |
| `OriginalScalarElasticNet` | Frozen-style own-target ElasticNet with interactions, refit inside the extension |
| `OwnTargetBaseElasticNet` | Separate scalar fit without interactions |
| `SharedCrossTargetBaseElasticNet` | Separate scalar fit using both targets' lagged histories |
| `MultiTaskElasticNet` | Genuine joint two-target estimator using the same shared allowlist |
| `ScaledTargetMultiTaskElasticNet` | Joint estimator with train-fold target scaling and inverse-transformed predictions |

Primary action-window RMSE:

| Target | Original scalar ElasticNet | Shared cross-target scalar | MultiTaskElasticNet | Target-scaled MultiTaskElasticNet |
| --- | ---: | ---: | ---: | ---: |
| NFC | 0.267018 | 0.260253 | 0.259323 | 0.259576 |
| Household | 0.135716 | 0.135640 | 0.119106 | 0.117681 |

For NFC, the improvement is spread across feature simplification, cross-target
histories, and joint estimation. For households, the meaningful improvement
comes mainly from genuine joint estimation. Target scaling modestly improves
household performance and leaves NFC essentially unchanged. These statements
describe predictive performance only.

### Thesis Placement

Main thesis:

1. Frozen scalar benchmark table with RMSE first and supplementary pooled
   `R^2` and `R2_OS`.
2. Controlled joint ElasticNet ablation table.
3. `MultiTaskElasticNet` as the main joint-output extension.
4. Target-scaled `MultiTaskElasticNet` as a robustness check.

Appendix or robustness discussion:

1. Full inner-fold and selected-parameter tables.
2. Optuna-versus-MARSopt tuning details and runtimes.
3. Scalar and joint MLP negative results and seed stability.
4. Full coefficient, SHAP, and EBM feature-comparison tables.

---

## Panel Data and ML Assumptions

The dataset is a country-month panel, not an IID cross-sectional dataset. Standard supervised ML models such as ElasticNet, EBM, XGBoost, and LightGBM can be trained on the panel after it is converted into a feature matrix, but they do not automatically understand panel structure.

The thesis handles this by:

1. Using expanding-window evaluation by calendar year.
2. Evaluating full year blocks across all countries instead of random rows.
3. Adding country indicators for ML models.
4. Using entity fixed effects in the econometric baselines.
5. Including lagged target and policy variables.
6. Avoiding random K-fold validation.

Country indicators help the model learn persistent cross-country differences, but they do not make the observations IID. The main protection against the panel IID problem is the time-aware evaluation design.

---

## Interpretation Rules

Machine learning interpretation is model interpretation, not causal inference.

Correct thesis language:

```text
SHAP values and EBM term functions explain how the trained models use features when forming predictions.
```

Incorrect thesis language:

```text
SHAP proves that a feature causes lending rates to change.
```

SHAP is used for tree-model prediction decomposition. EBM is used as the main inherently interpretable nonlinear model.

---

## Main Dataset

File:

```text
data/processed/panel.csv
```

Current panel after the policy-rate repair:

| Property | Value |
| --- | ---: |
| Countries | 19 |
| Months | 276 |
| Period | 2003-01 to 2025-12 |
| Rows | 5,244 |
| Columns | 23 |
| Duplicate country-date rows | 0 |

Audit file:

```text
outputs/reports/panel_fix_audit.md
```

### Policy-Rate Construction

The ECB policy rate is common to all countries in a given month.

The current convention is:

1. Convert the daily ECB policy-rate series to the start-of-month monthly rate.
2. Compute `dpolicy_rate` once at the ECB monthly level.
3. Copy the same monthly `policy_rate` and `dpolicy_rate` to all countries.
4. Define `is_action_window` as the policy-change month plus three following months.

This is why `dpolicy_rate` is the same for all countries in a month: there is only one ECB policy rate for the euro area. Countries differ in lending-rate responses, not in the ECB policy-rate shock itself.

### Data Dictionary

| Column | Meaning | Modeling Role |
| --- | --- | --- |
| `country` | Country code | Panel/entity identifier. |
| `date` | Monthly date | Time identifier. |
| `lending_rate_nfc` | Lending rate to non-financial corporations | NFC rate level. |
| `dlending_rate_nfc` | Monthly change in NFC lending rate | Main target. |
| `lending_rate_hh` | Household lending rate | Household rate level. |
| `dlending_rate_hh` | Monthly change in household lending rate | Secondary target. |
| `policy_rate` | ECB policy-rate level | Monetary policy stance. |
| `dpolicy_rate` | Monthly change in ECB policy rate | Main policy-change signal. |
| `is_action_window` | Policy-change month plus following three months | Evaluation flag, not main feature. |
| `is_zlb_era` | June 2014 to June 2022 indicator | Regime indicator. |
| `hicp_yoy` | Year-on-year HICP inflation | Macro control; lag before modeling. |
| `unemployment` | Unemployment rate | Macro control; lag before modeling. |
| `gdp_growth` | Real GDP growth with publication-lag alignment | Macro control. |
| `log_loan_to_gdp` | Log-transformed loan-to-GDP proxy | Credit depth control; lag before modeling. |
| `hhi` | Banking-sector concentration | Structural banking control. |
| `hhi_imputed` | HHI forward-fill indicator | Data-quality indicator. |
| `npl_ratio` | Non-performing loans ratio | Banking balance-sheet control. |
| `npl_stale` | NPL carried-forward indicator | Data-quality/staleness indicator. |
| `capital_ratio` | Bank capital-to-assets ratio | Banking balance-sheet control. |
| `capital_stale` | Capital ratio carried-forward indicator | Data-quality/staleness indicator. |
| `sovereign_spread` | Country yield spread relative to Germany | Sovereign-risk control; lag before modeling. |
| `euribor_3m` | Three-month Euribor | Market funding-rate control. |
| `euribor_vol` | Three-month rolling Euribor volatility | Money-market volatility control. |

### World Bank Variables

The World Bank is used for:

| Variable | Source Role |
| --- | --- |
| `npl_ratio` | Annual non-performing loans ratio. |
| `capital_ratio` | Annual bank capital-to-assets ratio. |

These variables are annual, lagged, and partly stale near the end of the sample. This is a limitation, not a fatal data issue. The `npl_stale` and `capital_stale` flags make the limitation visible to the model and to the thesis reader.

The downloaded World Bank GDP-growth file is not used in the final panel and is
preserved under `archive/raw_data_unused/`. `gdp_growth` comes from Eurostat
quarterly GDP with publication-lag alignment.

---

## Feature Engineering Principles for Modeling

The modeling pipeline must create features from an explicit allowlist.

Core dynamic features:

```text
dpolicy_rate
dpolicy_rate_lag1
dpolicy_rate_lag2
dpolicy_rate_lag3
policy_rate_lag1
lending_rate_target_lag1
dlending_rate_target_lag1
euribor_3m_lag1
euribor_vol_lag1
```

The reason for policy lags is simple: bank lending rates do not always adjust in the same month as an ECB policy move. If the ECB changes rates in month `t`, lending rates may still adjust in `t+1`, `t+2`, or `t+3`. Without policy lags, the model would see `dpolicy_rate = 0` in those later months and would not know that a recent ECB move occurred.

Controls should be lagged or already publication-lagged before modeling. The implementation details are in `docs/management/methodology_execution_plan.md`.

---

## Important Corrections Already Made

### Policy-Change Calculation

The earlier panel computed `dpolicy_rate` after stacking countries, which created false country-boundary policy changes in January 2003. This has been fixed in `src/data/preprocess.py`.

The corrected logic computes the ECB monthly policy-rate change once and merges it into the country panel.

### Action Window

The corrected action window now reflects true monthly ECB policy changes and their following three months. The number of action-window rows changed from 2,185 to 2,128 after repair.

### Stale Flags

`npl_stale` and `capital_stale` were added to mark rows where annual World Bank values were carried forward because the expected lagged year was unavailable.

### NFC Raw-Source Review

The frozen scalar audit flagged large NFC changes for Malta in September 2023
and Ireland in September 2024. The downloaded ECB MIR file contains the same
published lending-rate levels:

| Country and month | Prior level | Reviewed level | Monthly change |
| --- | ---: | ---: | ---: |
| Malta, September 2023 | 6.05 | 4.09 | -1.96 pp |
| Ireland, September 2024 | 5.72 | 4.41 | -1.31 pp |

These are outlying published values, not parser errors. The raw-source evidence
does not support changing `data/processed/panel.csv`. The review is documented
in `outputs/reports/raw_nfc_source_review.md`.

### Reproducibility Environment

Exact installed versions are locked in
`outputs/reproducibility/requirements-lock.txt`. The provenance report is
`outputs/reports/reproducibility_environment_report.md`.

The local environment contains `marsopt==0.2.0`, while the public PyPI project
page exposes `0.1.1`. The official repository commit
`31af6f56c6c4801b48976ca983f0e50cfd9cf006` sets version `0.2.0`. Official
metadata names Samet Copur and Ilker Birbil. The installed wheel does not contain
`direct_url.json`, so its precise wheel download origin cannot be reconstructed
from local metadata alone.

---

## Current Cautions

1. Superseded modeling notebooks and scripts have been moved to
   `archive/legacy_code/`. They are provenance only and should not be treated as
   final.
2. Old exploratory RMSE values have been moved under `outputs/archive/` and
   should not be quoted in the thesis.
3. Pre-final-panel exploratory EDA has been moved under `outputs/archive/`.
   Thesis-facing data-chapter artifacts generated from the repaired panel are
   stored in `outputs/thesis/data_chapter/`.
4. The methodology chapter must avoid claims like "proves the mechanism collapsed" unless supported by a specific non-causal/statistical result and phrased carefully.
5. The thesis should consistently use "predictive association", "model behavior", and "out-of-sample prediction" language.
6. A successful execution does not establish that the implementation is
   bug-free. Use the saved audits to state what was checked and keep unresolved
   limitations explicit.

---

## Core References for Methodology

- Kok Sorensen, C. and Werner, T. (2006). "Bank interest rate pass-through in the euro area: a cross country comparison." ECB Working Paper 580. <https://ideas.repec.org/p/ecb/ecbwps/2006580.html>
- de Bondt, G. (2002). "Retail bank interest rate pass-through: new evidence at the euro area level." ECB Working Paper 136. <https://ideas.repec.org/p/ecb/ecbwps/2002136.html>
- Medeiros, M. C., Vasconcelos, G. F. R., Veiga, A. and Zilberman, E. (2021). "Forecasting Inflation in a Data-Rich Environment: The Benefits of Machine Learning Methods." Journal of Business and Economic Statistics. <https://ideas.repec.org/a/taf/jnlbes/v39y2021i1p98-119.html>
- Mullainathan, S. and Spiess, J. (2017). "Machine Learning: An Applied Econometric Approach." Journal of Economic Perspectives. <https://benny.aeaweb.org/articles?id=10.1257%2Fjep.31.2.87>
- Athey, S. and Imbens, G. (2019). "Machine Learning Methods That Economists Should Know About." <https://arxiv.org/abs/1903.10075>
- Zou, H. and Hastie, T. (2005). "Regularization and Variable Selection via the Elastic Net." JRSS Series B. <https://academic.oup.com/jrsssb/article/67/2/301/7109482>
- Lundberg, S. M. and Lee, S.-I. (2017). "A Unified Approach to Interpreting Model Predictions." NeurIPS. <https://papers.neurips.cc/paper/7062-a-unified-approach-to-interpreting-model-predictions>
- Chen, T. and Guestrin, C. (2016). "XGBoost: A Scalable Tree Boosting System." <https://arxiv.org/abs/1603.02754>
- Ke, G. et al. (2017). "LightGBM: A Highly Efficient Gradient Boosting Decision Tree." NeurIPS. <https://proceedings.neurips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree.pdf>
- InterpretML documentation. "Explainable Boosting Machine." <https://interpret.ml/docs/ebm.html>
