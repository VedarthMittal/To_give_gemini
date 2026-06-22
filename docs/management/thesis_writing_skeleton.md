# Thesis Writing Skeleton and Claim Ledger

**Author:** Vedarth Mittal (student number 14167336)
**Title:** Nonlinear Interest Rate Pass-Through in the Euro Area: A Machine Learning Approach
**Prepared:** 2026-06-13
**Status:** Draft skeleton for approval. No prose drafted yet.

## How to read this document

Each chapter lists its sections. Under each section, every bullet is one intended
paragraph, written as the point that paragraph will make, followed by its basis in
square brackets. The basis is one of:

- `[cite: key]` a verified academic or official source (BibTeX key).
- `[data]` a fact from `data/processed/panel.csv` or a data-chapter artifact.
- `[result]` a number from a file in `outputs/`.
- `[author]` the author's own synthesis or design rationale.

No paragraph may rest on confident prose alone. Numbers are quoted exactly from
`outputs/` and rounded to 3 decimals in the text.

## Decisions baked into this skeleton

1. Seven chapters. No standalone robustness chapter (Ilker, meeting 4): the
   extensions and interpretation methods live inside Methodology, their findings
   inside Results.
2. Voice is third person ("this study", "the panel contains"), with a light "I"
   only for genuine authorial choices. No em dashes. No AI-jargon.
3. The causal boundary is stated cleanly once in the introduction and once in
   methodology. The repeated defensive disclaiming in the old draft is removed.
4. Honest headline: flexible machine learning does not beat the linear and
   econometric baselines. This is the finding, not a weakness.
5. Joint-output modelling is the third subquestion, framed predictively. It is
   the one genuine predictive gain and gives the thesis a positive close.
6. Worked examples are used where they make a mechanism concrete, never as
   decoration. Ilker endorsed this in meeting 3. The model examples are the
   Netherlands NFC target calculation (3.2) and the policy-lag walkthrough (4.3).
7. Figures serve the story. The existing artifacts in `outputs/` are the default,
   but where a different or new figure would explain a point better, it is
   generated rather than forced to fit an existing one.
8. Every citation is verified against its source and formatted in correct APA
   style. This is a hard requirement, not a polish step (see Citation status).

---

# Chapter 1 — Introduction
*Target length: about 2 pages. Motivate and preview only. No result numbers.*

### 1.1 Motivation
- The ECB sets one policy rate for the euro area, but firms and households borrow
  from banks, so the relevant question is how policy rates reach bank lending
  rates. [cite: ecb_transmission, ecb_mir_methodology]
- Pass-through is not one-to-one: adjustment is incomplete in the short run and
  stronger over longer horizons, and it differs across countries. [cite: deBondt2002, kok2006]
- This creates a natural prediction problem: the same policy signal is observed
  across the union, but the lending-rate response varies by country and month. [author]

### 1.2 Why responses differ
- Bank balance-sheet conditions (capital, non-performing loans, sovereign
  exposure) are linked to heterogeneous pass-through. [cite: altavilla2020]
- Funding costs matter because the policy rate is not always the marginal cost of
  funding. [cite: illes2019]
- Market structure matters: less competitive banking markets adjust differently. [cite: kok2006, vanleuvensteijn2013]
- These mechanisms motivate the macro, banking, funding, and sovereign-risk
  predictors used later. [author]

### 1.3 The sample period and why it is demanding
- The 2003 to 2025 window spans the low and negative-rate era and the rapid 2022
  tightening, so a predictive model must generalise across regimes. [cite: ecb_policy_rates, ecb_eb202306]
- One concrete anchor for the tightening cycle (refi rate path) without over-citing. [cite: ecb_mp230914]

### 1.4 This study
- Frame the task: predict the monthly change in bank lending rates, primary target
  NFC, secondary target house purchase, on a 19-country monthly panel. [author, data]
- Approach: benchmark nonlinear machine learning against linear and econometric
  baselines under time-aware evaluation, then interpret what the trained models
  use. State the predictive framing once, cleanly, here. [cite: deBondt2002, kok2006, mullainathan2017]

### 1.5 Research question and subquestions
- Central question (verbatim from the locked wording). [author]
- SQ1 predictive performance; SQ2 model interpretation; SQ3 joint-output gain. [author]

### 1.6 Roadmap
- One short paragraph mapping chapters 2 to 7. Update to final structure. [author]

---

# Chapter 2 — Literature Review
*Argument chains, not summaries. Each cited paper explains a design choice. This is
the chapter where Thesis A's "say what it implies for your design" rule is applied.*

### 2.1 Pass-through as a prediction target
- Define pass-through and why the object of interest is the monthly lending-rate
  change, not the policy rate. [cite: ecb_transmission, ecb_mir_methodology]
- Empirical pass-through is incomplete and gradual; this defines a dynamic
  prediction task. [cite: deBondt2002]
- Cross-country heterogeneity is a central empirical fact, which justifies country
  conditioning. [cite: kok2006, andries2016]

### 2.2 Econometric pass-through models as benchmarks
- Error-correction models are the standard tool and the right domain benchmark. [cite: deBondt2002, kok2006]
- Market reference rates (Euribor) motivate the ECM_euribor variant alongside the
  policy-rate variant. [cite: illes2019]
- Nonlinear and asymmetric pass-through work shows the literature already doubts a
  single linear rule, which motivates testing flexible functions. [cite: belke2013]

### 2.3 Observable frictions as feature families
- Balance-sheet impairment and asset quality link to heterogeneous pass-through;
  motivates NPL and capital ratios. [cite: altavilla2020, holton2018]
- Sovereign risk and the bank-sovereign nexus motivate sovereign spreads. [cite: altavilla2020, holton2018]
- Banking competition and concentration motivate the HHI. [cite: vanleuvensteijn2013, leroy2016]
- Close the section by tying each feature family to the prediction design. [author]

### 2.4 Monetary regimes and delayed adjustment
- Forecast relationships can shift across regimes, which motivates time-aware
  evaluation over calendar periods. [cite: giacomini2009]
- The negative-rate era changes bank behaviour near the deposit lower bound;
  motivates the regime indicator and policy lags. [cite: heider2019]
- The 2022 tightening is the opposite environment and a hard generalisation test. [cite: ecb_policy_rates, ecb_eb202306]
- Optional recent anchor for the tightening-cycle lending-rate gap. [cite: reimers2025]

### 2.5 Machine learning for economic prediction
- Supervised ML estimates a prediction function evaluated by out-of-sample loss;
  suited to comparing forecasting rules. [cite: mullainathan2017, athey2019]
- ML improves macro forecasting in data-rich settings and is now standard at the
  ECB; methodological, not topical, relevance. [cite: medeiros2021, lenza2023]
- Panel and time-series ML needs leakage-aware evaluation; motivates the design in
  Chapter 4. [cite: cerqua2025]
- Interpretation tools: SHAP for tree models, EBM as a glass-box additive model. [cite: lundberg2017, nori2019]

### 2.6 Research gap
- Pass-through literature supplies structure and econometric baselines but is not
  built as an out-of-sample ML benchmark. [cite: deBondt2002, kok2006, altavilla2020, holton2018, illes2019, vanleuvensteijn2013]
- ML forecasting literature supplies the framework but not the euro-area
  lending-rate application. [cite: mullainathan2017, athey2019, medeiros2021, lenza2023]
- State the gap with safe wording ("I do not find a study that combines..."), and
  state the contribution. [author]

---

# Chapter 3 — Data and Preprocessing
*Already close to thesis-ready. Re-voice for flow; keep all numbers. Re-verify each
against its CSV during drafting.*

### 3.1 Dataset coverage and sources
- Panel definition: one record per country-month, 19 countries, 276 months,
  5,244 possible rows. [data]
- Scope note: the panel covers the 19 countries that were in the euro area across
  the sample. Croatia is excluded because it adopted the euro only in 2023, which
  leaves too little in-sample history for the evaluation design. State this plainly
  as a deliberate scope choice. [author, data]
- Source-by-source description and the data-sources table. [cite: ecb_mir_methodology, ecb_sdw, ecb_policy_rates, eurostat_database, worldbank_gfdd]
- Coverage starts and the country-coverage heatmap; gaps concentrated early. [data; fig: country_coverage_heatmap]

### 3.2 Prediction outcomes and policy timing
- Define the two targets as monthly differences, in percentage points, with the
  Netherlands worked example. [data]
- Policy rate is common across countries; start-of-month convention; change
  computed at ECB level before merge. [cite: ecb_policy_rates]
- Action window definition (change month plus three), 46 change months, 2,128
  action-window rows, and that the flag is for scoring only, not a predictor. [data; fig: policy_rate_action_windows]

### 3.3 Lending-rate patterns in the sample
- Dispersion figure: common movements over time plus persistent cross-country
  differences. [data; fig: lending_rate_dispersion_over_time]
- Target scale table: near-zero means, NFC roughly twice as volatile as household. [data; tab: target_scale]

### 3.4 Temporal alignment of source data
- Why alignment matters: never assign a value earlier than it could be observed. [author]
- Alignment-rule table by frequency. [data; tab: temporal_alignment]
- Derived transforms (HICP yoy, sovereign spread, Euribor volatility, log
  loan-to-GDP) and the conservative quarterly-GDP publication rule. [cite: eurostat_gdp_timing]
- Annual variables lagged one year, carry-forward with stale flags (324 NPL, 324
  capital). [data]

### 3.5 Missing data and data quality
- Missingness arises for identifiable reasons (coverage starts, differencing,
  yoy, volatility windows). [data]
- Missingness figure and the 499 missing per target decomposition (480 plus 19). [data; fig: missingness_bar_chart]
- Why World Bank variables are kept despite annual and stale limitations, with the
  flags making the limitation visible. [author]
- No target imputation; predictor gaps handled per fold, not by global
  complete-case deletion. [author]

### 3.6 Evaluation sample
- 2013 to 2025, 13 annual test years, 2,964 possible, 2,926 scored, 986
  action-window and 1,940 outside. [data; tab: evaluation_sample]
- Closing paragraph: dataset preserves structure, records gaps, applies timing
  rules before any model is fit; hands off to Chapter 4. [author]

---

# Chapter 4 — Methodology and Model Design
*Absorbs every extension and interpretation method. Pre-commit the predictive-only
boundary and the interpretation caveats here, Thesis A style.*

### 4.1 Methodological overview
- The three principles: information available under timing rules, calendar-order
  selection and evaluation, separation of accuracy from interpretation. [author]
- Preview of the model ladder from ZeroChange to joint-output. [author]

### 4.2 Prediction task and information set
- Formal prediction unit, the two targets, the fitted-function notation. [author]
- The information set contents; scalar versus joint framing. [author]
- Action windows define the primary scoring subset and are never a predictor. [author]

### 4.3 Predictor design
- Predictor families table and the economic role of each. [cite: deBondt2002, kok2006]
- Policy-change plus three lags, with the April-to-July worked example. [author]
- The 20 controlled ElasticNet interaction terms and why only that model gets them. [author]
- Allowlist discipline; identifiers and the action-window flag excluded. [author]

### 4.4 Chronological evaluation design
- Expanding windows and why a random split leaks in a panel. [cite: cerqua2025]
- 13 outer folds, train-before-test definition, expanding estimation sample. [cite: tashman2000]
- Nested inner validation (Y-3, Y-2, Y-1), ranked by mean RMSE. [author; fig: evaluation_timeline]
- The inner action-window to all-month fallback below 19 action rows, stated with
  its frequency and effect. [result: methodology_validation_report]
- Refit on full outer train, pool 13 folds before scoring. [author]
- Conditional one-month-ahead nature, not a 12-month forecast. [author]

### 4.5 Preprocessing and leakage controls
- Fit every learned transform inside the training fold; per-family table. [author]
- Native missing-value handling for EBM, XGBoost, LightGBM. [cite: interpret_ebm_docs, xgboost_missing_docs, lightgbm_missing_docs]
- Country indicators do not remove serial dependence; chronological separation is
  the main control. [author]
- ECM long-run term re-estimated per fold to avoid leakage. [author]

### 4.6 Model suite
- Scalar model table and the role of each model. [author]
- Naive and econometric benchmarks: ZeroChange, PolicyLagFE_OLS, ECM equations. [cite: deBondt2002, kok2006]
- ElasticNet objective and why it suits correlated predictors. [cite: zou2005]
- EBM additive structure and inspectable functions. [cite: nori2019]
- XGBoost and LightGBM as boosted-tree benchmarks. [cite: chen2016, ke2017]
- MLP as a shallow neural comparator. [cite: sklearn_mlp]

### 4.7 Model selection and hyperparameter search
- Compact candidate grids table and the rationale for small grids in monthly folds. [author]
- EBM, XGBoost, LightGBM settings; seed 42. [author]
- MLP architectures and the seed-stability refit (42, 123, 2026). [author]
- The XGBoost search comparison: CompactGrid reference versus Optuna and MARSopt,
  8 trials each, shared ranges. Framed as a method-of-search question. [cite: akiba2019, marsopt_docs]

### 4.8 Joint-output learning
- Motivation: do the two segments share predictive structure (links to SQ3). [author]
- Controlled comparison table (original scalar, own-target base, shared
  cross-target, MultiTask, scaled MultiTask, joint MLP). [author]
- MultiTaskElasticNet objective and the mixed norm. [cite: liu2009, sklearn_multitask_elasticnet]
- Target scaling rationale; vector-valued XGBoost left out (experimental support),
  mentioned briefly. [author]
- Joint scoring rule (mean of target RMSEs for selection, reported separately). [author]

### 4.9 Evaluation measures
- RMSE primary, in percentage points; action-window first, all-month second. [author]
- Pooled R-squared and benchmark-relative R2_OS against ZeroChange and
  PolicyLagFE_OLS. No MAE in thesis-facing tables. [author]

### 4.10 Model interpretation
- Interpretation on the final 2025 fold only; state this scope plainly. [author]
- ElasticNet signed coefficients and mean absolute contributions. [author]
- SHAP for trees, EBM term importance and shape functions. [cite: lundberg2017, nori2019]
- Cross-model normalisation; correlated predictors split attribution; results
  describe model behaviour, not causation. This is the second and final causal
  caveat. [author]

### 4.11 Implementation and reproducibility
- Python 3.13 stack, seeds, separate audited modules sharing folds. [author]
- marsopt 0.2.0 is a pinned GitHub-commit build, documented in the reproducibility
  outputs. [result: reproducibility_environment_report]

---

# Chapter 5 — Empirical Results
*Report then interpret, one finding per short paragraph. All numbers from outputs/.
Lead with the honest headline.*

### 5.1 Scalar benchmark results (SQ1)
- NFC action-window table: ElasticNet best at 0.267, beating ZeroChange 0.311 and
  every tree model; EBM 0.281, XGBoost 0.288, LightGBM 0.284. [result: model_performance_nfc]
- Household action-window table: PolicyLagFE_OLS best at 0.123, ECM_euribor 0.123,
  ahead of all ML; ElasticNet 0.136. [result: model_performance_hh]
- Interpretation: flexible ML does not beat regularised-linear and econometric
  baselines in this panel. State it directly as the finding. [author]
- R2_OS framing: NFC ElasticNet about 0.262 versus ZeroChange; household
  PolicyLagFE_OLS about 0.274. [result: model_performance_with_improvement_*]
- All-month results as the secondary view, same qualitative ranking. [result: model_performance_nfc, model_performance_hh]

### 5.2 Hyperparameter-search comparison
- XGBoost does not improve under Optuna or MARSopt: NFC CompactGrid 0.288 best,
  household Optuna 0.141 best, differences small. The conclusion is unchanged. [result: xgb_tuning_performance]
- Short interpretation: the result is not an artifact of a thin grid. [author]

### 5.3 Neural-network benchmark
- The MLP underperforms ZeroChange for both targets (NFC best MLP 0.333 versus
  0.311; household 0.205 versus 0.144) with negative R2_OS. Presented as a failed
  benchmark, not a peer model. [result: mlp_performance]
- Seed stability shows the failure is not a single-seed accident. [result: mlp_seed_stability]

### 5.4 Joint-output results (SQ3)
- Controlled ElasticNet ablation: NFC improves modestly from 0.267 to 0.259 across
  simplification, cross-target histories, and joint estimation. [result: multioutput_performance]
- Household improves materially from 0.136 to 0.119 via genuine joint estimation,
  with target scaling reaching 0.118. This is the one real predictive gain. [result: multioutput_performance]
- The joint MLP fails (negative R2), consistent with 5.3. [result: multioutput_performance]
- Interpretation: shared structure helps the lower-variance household target most. [author]

### 5.5 Model interpretation (SQ2)
- Tree SHAP: both tree models rank lagged NFC adjustment and policy-rate lags
  among the strongest signals; household predictions lean on policy lags,
  inflation, and household-rate history. [result: shap_*; fig: shap_*_mean_abs]
- EBM term importance and shape functions corroborate the lagged-policy and
  lagged-own-rate emphasis. [result: ebm_*; fig: ebm_*_term_importance]
- ElasticNet coefficients and contributions versus SHAP: recurring high-ranked
  features across models. [result: feature_comparison_*; fig: feature_comparison_*]
- Interpretation: models rely on persistence and recent policy moves; sovereign
  spread and balance-sheet variables contribute less. Behaviour, not causation. [author]

---

# Chapter 6 — Discussion, Limitations and Future Research

### 6.1 Answering the research questions
- SQ1: nonlinear ML does not improve out-of-sample accuracy over linear and
  econometric baselines here. [result; author]
- SQ2: trained models rely mainly on lagged policy changes and lagged own-rate
  history, consistent with the dynamic pass-through literature. [author; cite: deBondt2002, kok2006]
- SQ3: joint estimation improves prediction, most for households. [result; author]

### 6.2 Relation to prior literature
- Consistent with incomplete, delayed, heterogeneous adjustment. [cite: deBondt2002, kok2006, andries2016]
- Consistent with ML being no panacea in small, noisy macro panels, against the
  data-rich settings where ML shines. [cite: medeiros2021, athey2019]
- Why regularised structure generalises better than unconstrained complexity here. [author]

### 6.3 Limitations
- Annual, partly stale World Bank banking variables; directional caveat. [data; author]
- Proxy nature of some predictors (HHI, sovereign spread); not validated against
  alternatives. [author]
- Interpretation computed on the 2025 fold only. [author]
- Predictive design does not identify causal mechanisms; stated once, precisely. [author]
- Small per-fold action-window samples and the inner-fallback rule. [result: methodology_validation_report]

### 6.4 Future research
- Richer balance-sheet data at higher frequency; bank-level panels. [author]
- Alternative joint and multi-task architectures; probabilistic forecasts. [author]
- Extension to deposit rates or other loan segments. [author]

---

# Chapter 7 — Conclusion
*Short, about one page. No new evidence.*

- Restate the question and the predictive benchmark design in two sentences. [author]
- The honest headline: disciplined linear structure predicts euro-area
  lending-rate changes at least as well as flexible ML, which leans on persistence
  and recent policy moves. [result; author]
- The positive contribution: joint estimation improves household prediction. [result]
- The contribution as a careful, leakage-aware, reproducible benchmark, honestly
  reported. Close on what this enables for future work. [author]

---

# Appendix A — Supplementary Methodological Details and Diagnostics

- Full inner-fold results and selected hyperparameters per fold. [result: *_inner_fold_results, *_selected_hyperparameters]
- Optuna versus MARSopt trial details and runtimes. [result: xgb_tuning_trials]
- Full scalar and joint MLP tables and seed stability. [result: mlp_*, multioutput_*]
- Full coefficient, SHAP, and EBM feature-comparison tables and dependence plots. [result: feature_comparison_*, shap_*, ebm_*]
- Panel policy-fix note (action-window rows 2,185 to 2,128). [result: panel_fix_audit]
- Temporal-order checks per module. [result: *_temporal_checks]

---

# Compliance and fix checklist (parallel track, not drafting)

1. Front page student number: change 14167339 to 14167336 in `main.tex`. Same
   wrong number appears in the meeting 4 deck and `thesis_master_context.md`. [author confirmed]
2. Statement of Originality: AI use is permitted under the programme rules as long
   as the author can defend every line and owns the work, which is exactly the
   workflow used here (verified claim, author sign-off per chapter). The remaining
   action is to insert the official 2025 to 2026 Canvas wording and confirm the
   AI-disclosure line with Ilker. Author and supervisor only. [open]
3. Set an explicit final-version date instead of `\today`. [fixable]
4. Reconcile subquestion count: master context says two, this skeleton uses three. [fixable]
5. Round all result tables to 3 decimals in text. [drafting rule]
6. Reconcile feature-group counts between Data and Methodology chapters. [fixable]
7. Unify chapter heading placement (some files carry their own \chapter, others
   rely on main.tex). [fixable]
8. Confirm current Canvas grading grid and submission filename convention. [open]
9. Drop or place the orphan bib entries (bonhomme2015 is a fossil of the dropped
   clustering subquestion; confirm leroy2016 and reimers2025 are used here). [fixable]

---

# Citation status

APA is the required style and correctness is non-negotiable. The workflow for
every citation is: confirm the source exists, confirm title, authors, year, venue,
confirm it actually supports the claim, then format the BibTeX entry so it renders
in correct APA. The bibliography style is moved from `apalike` to a proper APA
style (apacite or biblatex-apa) so in-text and reference-list formatting are true
APA, not the apalike approximation. A separate verified-citation ledger records the
source link or DOI for each key.

- Verified and in use (Ch 1 to 4): 35 keys resolve against BibTeXTemplate.bib, but
  each is re-checked for APA correctness during drafting, not assumed correct.
- To verify before they enter prose: borio2017, altavilla2018 (negative-rate and
  profitability context if 2.4 needs them), reimers2025 (tightening-cycle anchor).
- Candidate to remove: bonhomme2015 (fossil of the dropped clustering subquestion).
- Rule: no citation enters the draft without a checked title, authors, year, venue,
  DOI or stable link, and the exact claim it supports.
