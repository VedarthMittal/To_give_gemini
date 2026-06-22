# Chapter 4 Reading and Research Phase Note

**Purpose:** This is the gate deliverable required by the methodology writing handoff (Section 3). It records, from a careful first-hand reading of the model code, exactly how each model was built, and it records the per-method reference check against the bibliography. No chapter structure or prose is proposed here. The spine comes only after this note is reviewed.

**What was read:** the full scalar pipeline (`src/models/run_modeling_pipeline.py`, all 1,681 lines), the shared utilities (`extension_utils.py`), the four extension scripts (`run_mlp_extension.py`, `run_xgb_tuning_extension.py`, `run_multioutput_extension.py`, `run_feature_comparison.py`), the metric and environment scripts, the data boundary file (`src/data/preprocess.py`), the modeling audit and the extension audits, the feature-set and hyperparameter tables, the full bibliography, Chapter 1 and the forward-references in Chapter 3, the writing-style guide, the methodology execution plan (the contract), the methodology blueprint, and the supervisor follow-up.

---

## Part 0: The Chapter 3 to Chapter 4 boundary

This matters because Chapter 4 must not repeat Chapter 3, and Chapter 3 has made two explicit promises that Chapter 4 must honour.

**Where Chapter 3 ends.** `src/data/preprocess.py` produces `data/processed/panel.csv`: a balanced spine of 19 countries times 276 months (January 2003 to December 2025), 5,244 rows. It performs the data construction: source merging, the publication-timing alignments (the 12-month lag on the annual banking variables, the GDP publication matrix), the regime flag (`is_zlb_era`, June 2014 to June 2022), the stale and imputed flags, the differenced targets (`dlending_rate_nfc`, `dlending_rate_hh`), and the action-window flag itself (`is_action_window`, defined as the policy-change month plus a three-month carry-forward, a rolling 4-month max). The 23 columns of `panel.csv` are the raw material Chapter 4 inherits.

**Where Chapter 4 begins.** `load_and_engineer_panel()` in `run_modeling_pipeline.py` is the first Chapter 4 step. It is feature engineering, not data construction. On the cleaned panel it builds: the policy-rate-change lags 1 to 3; the one-month lags of `policy_rate`, `euribor_3m`, `euribor_vol`, `hicp_yoy`, `unemployment`, `log_loan_to_gdp`, `sovereign_spread`; the lagged target level and lagged target change for each target; the 20 interaction terms; and the `year` column used for the folds. This is the matrix the models actually see, and it is the proper subject of the predictor-design section.

**The two promises Chapter 3 makes (must be honoured):**
1. "these predictors are lagged before entering the models, as Chapter 4 sets out" (the lag construction).
2. "the years 2013 to 2025 ... Chapter 4 sets out this expanding-window design in full."

**Numbers Chapter 3 already states (Chapter 4 must stay consistent and not re-derive):** 2,964 country-months in 2013 to 2025; 2,926 scored (where the target exists); 986 inside action windows, 1,940 outside; targets missing in 499 country-months per series. The modeling audit confirms the 986 action-window and 2,926 all-month pooled counts exactly.

---

## Part A: Model-by-model implementation note (the truth of what was done)

### Shared feature families (defined once in the scalar pipeline)

- **Policy-rate-change lags (`POLICY_LAG_FEATURES`, 4):** `dpolicy_rate`, `dpolicy_rate_lag1`, `dpolicy_rate_lag2`, `dpolicy_rate_lag3`.
- **Market (`MARKET_FEATURES`, 3):** `policy_rate_lag1`, `euribor_3m_lag1`, `euribor_vol_lag1`.
- **Target history (2 per target):** `lending_rate_{t}_lag1` (level lag) and `dlending_rate_{t}_lag1` (change lag).
- **Controls (`CONTROL_FEATURES`, 12):** `hicp_yoy_lag1`, `unemployment_lag1`, `gdp_growth`, `log_loan_to_gdp_lag1`, `sovereign_spread_lag1`, `hhi`, `hhi_imputed`, `npl_ratio`, `npl_stale`, `capital_ratio`, `capital_stale`, `is_zlb_era`.
- **Interaction moderators (`INTERACTION_MODERATORS`, 5):** `is_zlb_era`, `sovereign_spread_lag1`, `npl_ratio`, `capital_ratio`, `hhi`. The 20 interactions are the full product of the 4 policy-change lags with these 5 moderators.

So the **base feature set** is 4 + 3 + 2 + 12 = 21 numeric features. The **ElasticNet set** adds the 20 interactions = 41. These counts are confirmed against `model_feature_sets.csv` after the per-model expansion below.

**Two pieces of machinery shared by the linear models:**
- `add_linear_missing_indicators` adds, for every numeric feature, a binary `{feature}_missing` column, then the column transformer applies median imputation (fit on the training fold) and, where requested, standardisation (fit on the training fold), plus one-hot country dummies with the first country dropped.
- `tree_matrix` (for EBM, XGBoost, LightGBM) keeps numeric features as-is (no imputation, no scaling), casts booleans to int, and appends one-hot country dummies for all 19 countries (no drop). Missing values are left in place for the tree learners to handle natively.

Confirmed feature-column counts in `model_feature_sets.csv` (NFC): ZeroChange 1, PolicyLagFE_OLS 26, ECM (each) 56, ElasticNet 100, tree models (each) 40. These decompose exactly: e.g. ElasticNet = 41 base + 41 missing indicators + 18 country dummies = 100; tree = 21 base + 19 country dummies = 40; OLS = 4 policy lags + 4 missing indicators + 18 country dummies = 26.

### The headline model suite (the ten models)

**1. ZeroChange (naive baseline).** Predicts exactly 0 for every row: no monthly change. No features, no parameters. It is the reference for `R2_OS` and the floor any useful model must beat. Built inline in `run_target`.

**2. PolicyLagFE_OLS (econometric benchmark).** `sklearn.LinearRegression`, unscaled, on the 4 policy-rate-change lags plus their missing indicators plus 18 country dummies. It is a country-fixed-effects regression of the monthly change on current and recent policy-rate changes: a transparent linear pass-through benchmark with a country-specific intercept and a common slope on each lag. No tuning.

**3. ECM_policy (error-correction benchmark, policy-rate reference).** Two stages, both fit inside the outer training fold only.
- *Long run:* OLS (`np.linalg.lstsq`) of the lending-rate **level** on the policy-rate level plus country dummies (country-specific intercepts, one common long-run slope `beta`). The fitted residual is the error-correction term (ECT). The fold-specific `beta` for NFC rises from about 0.709 in the 2013 fold to about 0.767 in the 2025 fold; for households it is lower (about 0.638 in 2025). These are in the modeling audit.
- *Short run:* `LinearRegression`, unscaled, of the monthly change on the 4 policy-change lags, the **lagged** ECT (`ECT_policy_rate_lag1`), the 12 controls, and `euribor_3m_lag1` + `euribor_vol_lag1`. The lagged ECT is what pulls the lending rate back toward its long-run relationship with the policy rate. 56 columns after indicators and dummies.

**4. ECM_euribor (error-correction benchmark, Euribor reference).** Identical machinery to ECM_policy, but the long-run level relationship and ECT use the three-month Euribor as the reference rate instead of the policy rate. It is a deliberate alternative specification (funding-cost anchor rather than policy anchor), not a robustness afterthought; the contract is explicit that it is "not labelled as a robustness model." Its 2025 NFC long-run slope is about 0.703.

**5. ElasticNet (regularised linear ML model).** `sklearn.ElasticNet`, `max_iter=20000`, `random_state=42`, predictors standardised inside the fold. Feature set is the base 21 plus the 20 controlled interactions. Tuned over a 6-point grid: `alpha` in {0.001, 0.01, 0.1} times `l1_ratio` in {0.2, 0.8}. The selected pair changes by fold (the expanding window re-tunes each year); for the 2025 NFC fold it is `alpha=0.01, l1_ratio=0.8`. This is the model that demonstrates the framing point: a linear model can be a machine-learning model, so the contrast axis is flexible/nonlinear versus linear, not ML versus non-ML.

**6. EBM (glass-box additive nonlinear model).** `interpret.glassbox.ExplainableBoostingRegressor`, fixed controls `outer_bags=2, inner_bags=0, validation_size=0.15, max_rounds=1200, early_stopping_rounds=50`. Feature set is the tree matrix (base 21 + 19 country dummies, native missing handling). Tuned over 2 candidates: additive-only (`interactions=0, max_leaves=2, learning_rate=0.04`) versus a small pairwise-interaction variant (`interactions=5, max_leaves=3, learning_rate=0.03`). For 2025 NFC the additive (`interactions=0`) candidate was selected. It is a generalised additive model fit by cyclic boosting, giving one shape function per feature that can be read directly.

**7. XGBoost (boosted trees).** `xgboost.XGBRegressor`, `objective=reg:squarederror`, `tree_method=hist`, `random_state=42`, `n_jobs=1`. Tree matrix features, native missing handling. Tuned over 3 fixed candidates varying depth (2 to 4), tree count (120 to 180), learning rate, subsampling, `reg_lambda`, and `min_child_weight`. For 2025 NFC the `max_depth=4` candidate was selected.

**8. LightGBM (boosted trees, leaf-wise).** `lightgbm.LGBMRegressor`, `objective=regression`, `random_state=42`, `force_col_wise=True`. Tree matrix features, native missing handling. Tuned over 3 fixed candidates varying `num_leaves` (7 to 15), depth (3, 4, unlimited), and the same regularisation knobs. For 2025 NFC the unlimited-depth, 15-leaf candidate was selected. It is the leaf-wise-growth counterpart to XGBoost and serves as a second boosted-tree comparator.

**9. MLP (shallow neural comparator).** `sklearn.neural_network.MLPRegressor`, ReLU, Adam, `alpha=0.001`, `learning_rate_init=0.001`, `max_iter=400`, `early_stopping=False`. Lives in `run_mlp_extension.py`. Features are the **base 21** (no interactions), standardised in-fold. Architecture is selected per fold from {(16,), (32,), (32,16)} using seed 42, then the chosen architecture is refit with seeds 42, 123, 2026 to report seed stability. `early_stopping=False` is deliberate so sklearn does not carve out a random internal validation split that would break the chronological design. The code and audit frame it honestly as a robustness comparator, not the centrepiece; convergence warnings are logged.

**10. MultiTaskElasticNet (joint-output model).** `sklearn.linear_model.MultiTaskElasticNet`, `max_iter=20000`. Lives in `run_multioutput_extension.py`. Predicts both target changes at once using a shared coefficient-support penalty (the L2,1 mixed norm), on the shared joint feature set (base families plus **both** targets' level and change lags, no interactions). Same 6-point alpha/l1 grid; joint candidates are ranked by the mean of the two target-specific inner RMSE values. Reported per target, never as a single hidden aggregate.

### The joint-output comparison (the controlled ablation around model 10)

`run_multioutput_extension.py` runs a deliberately controlled six-step sequence so the source of any joint-modelling gain is isolated, on the joint-eligible rows (both targets present) only:
1. **OriginalScalarElasticNet** (own-target interactions, separate per-target fits).
2. **OwnTargetBaseElasticNet** (remove the interactions).
3. **SharedCrossTargetBaseElasticNet** (add the other target's lagged history as predictors, still separate fits).
4. **MultiTaskElasticNet** (same shared features, but genuine joint estimation).
5. **ScaledTargetMultiTaskElasticNet** (also standardise each target in-fold, since NFC changes are more variable than household changes).
6. **JointMLP** (native two-output MLP, seeds 42/123/2026).

This decomposition lets the chapter say exactly which change (dropping interactions, adding cross-target history, switching to joint estimation, scaling targets) does the work. The supervisor note records that for households the gain comes mainly from joint estimation; for NFC the improvements are incremental. XGBoost multi-output was deliberately excluded (its joint support is documented as work in progress, and `MultiOutputRegressor` would fit separate estimators, which is not genuine joint learning).

### The XGBoost search comparison (around model 7)

`run_xgb_tuning_extension.py` compares three ways of choosing XGBoost hyperparameters, each seeing only the three inner validation years per outer fold: **CompactGrid** (the 3 fixed candidates, a reference, not equal-budget), **Optuna** (TPE sampler, 8 trials), and **MARSopt** (8 trials). Both searchers share one space: tree count {80..240 by 20}, depth {2..5}, learning rate [0.02, 0.10] log, subsample and colsample [0.70, 1.00], `reg_lambda` [1, 15] log, `min_child_weight` [1, 5], seed 42. `marsopt==0.2.0` is a pinned build; the environment report documents the provenance carefully and makes no authorship or supervisory claim.

### The interpretation work (around the trained models)

`run_feature_comparison.py` refits the frozen scalar specifications on data before 2025 and summarises behaviour on the 2025 outer-test fold only, reusing the frozen 2025 hyperparameters: ElasticNet signed standardised coefficients and mean absolute linear contributions (mean of |beta_j x_j| on 2025 rows); mean absolute SHAP values for XGBoost and LightGBM (`shap.TreeExplainer`); EBM global term importances and fitted term functions. Magnitudes are normalised within each model before any rank comparison. The audit states plainly that these are post-hoc descriptions of fitted behaviour, that correlated predictors redistribute attribution, and that none of it is causal.

### Experimental-design facts that every model inherits

- **Expanding window:** outer test years 2013 to 2025 (13 folds). For outer year Y, train on all dates before Y, test on Y. The modeling audit confirms `train_end < test_start` for every fold.
- **Nested validation:** for each outer fold, three chronological inner validation years Y-3, Y-2, Y-1; for inner year V, train before V and validate on V. Candidates ranked by mean inner action-window RMSE.
- **The small-fold fallback:** if an inner validation year has fewer than `MIN_ACTION_VALIDATION_OBS = 19` action-window rows, that fold scores on all-month RMSE instead. The threshold equals one full monthly cross-section of the 19 countries. This fallback fires heavily in 2017 to 2021, where the policy rate was flat and several test years have zero action-window months (visible in the audit fold table).
- **Refit and pool:** after selection, the model is refit on the whole outer-training block and predicts the test year. Predictions are concatenated across all folds, and pooled metrics are computed on the concatenation (not as an average of annual metrics).
- **Conditional one-month-ahead:** within a test year, later months use observed lags from earlier months in the same year, so this is a sequence of one-month-ahead predictions, not one fixed twelve-month-ahead forecast.
- **Leakage controls:** all learned preprocessing (imputation, scaling, ECM long-run, target scaling, tuning) is fit inside the training fold; `is_action_window` is scoring metadata only and never a feature.
- **Reproducibility:** Python 3.13.11; seed 42 throughout; exact versions in `outputs/reproducibility/requirements-lock.txt`.

---

## Part B: Per-method reference check

All keys below exist in `BibTeXTemplate.bib` and were checked for APA correctness. The skeleton's citation status records 35 keys verified for Chapters 1 to 4; nothing required for Chapter 4 is missing or unverified. One honest sentence each on how the method works and why it suits a small, noisy, correlated macro-financial panel.

| Method | Key(s) | Bib status | How it works / why it fits |
| --- | --- | --- | --- |
| Error-correction pass-through | `deBondt2002`, `kok2006` | Present, APA OK (ECB working papers) | Models a long-run level relationship between lending and reference rates plus a short-run correction toward it; the canonical euro-area pass-through benchmark, so it anchors the linear comparison the thesis is built around. |
| ElasticNet | `zou2005` | Present, APA OK | Linear regression with a mix of L1 and L2 penalties; the penalty stabilises estimation and selects among correlated predictors, which is exactly the small-n, many-collinear-features situation here. |
| EBM | `nori2019`, `interpret_ebm_docs` | Both present, APA OK | A generalised additive model fit by gentle cyclic boosting, giving one readable shape function per feature; it adds nonlinearity while staying inspectable, fitting the thesis goal of flexibility without a black box. |
| XGBoost | `chen2016` | Present, APA OK | Second-order gradient boosting of shallow regression trees with regularisation; captures interactions and nonlinearities and handles missing values natively, a strong nonlinear comparator. |
| LightGBM | `ke2017` | Present, APA OK | Leaf-wise histogram-based gradient boosting; a fast, differently-grown boosted-tree model that serves as a second nonlinear comparator to test robustness of the tree result. |
| SHAP | `lundberg2017` | Present, APA OK | Allocates each prediction among features using a game-theoretic additive attribution; gives a consistent post-hoc importance read for the otherwise opaque tree models. |
| Shallow MLP | `sklearn_mlp` | Present, APA OK (docs) | A small feed-forward neural network trained by backpropagation; included as a flexible function approximator and an honest robustness check that more capacity need not help on this sample size. |
| MultiTaskElasticNet | `sklearn_multitask_elasticnet`, mixed-norm theory `liu2009`, multitask framing `caruana1997` | All present, APA OK | ElasticNet with an L2,1 penalty that ties feature selection across the two targets; tests whether sharing structure across the corporate and household equations improves prediction. |
| ML for economic prediction (framing) | `mullainathan2017`, `athey2019`, `medeiros2021` | Present, APA OK | Establish prediction (out-of-sample, not in-sample fit) as the object and machine learning as the tool in data-rich macro-finance settings. |
| Panel-leakage / evaluation | `cerqua2025` (panel ML misuse), `tashman2000` (out-of-sample testing), `giacomini2009` (forecast breakdown) | Present, APA OK | Justify why random row splitting leaks in a panel and why chronological, rolling-origin evaluation is required. |
| Hyperparameter search | `akiba2019` (Optuna), `marsopt_docs` (MARSopt) | Present, APA OK | Sample-efficient search over the tuning space; the comparison tests whether smarter search changes the tree conclusion under a fixed small budget. |
| Tree native missing handling | `xgboost_missing_docs`, `lightgbm_missing_docs` | Present, APA OK (docs) | Cited to justify leaving missing predictor values in place for the tree learners rather than imputing them. |

Optional supporting context already in the bib and usable if a sentence needs it: `gu2020` and `gouletcoulombe2022` (machine learning in asset pricing and macro forecasting). Two keys flagged in the skeleton as not-yet-needed (`borio2017`, `altavilla2018`) relate to Chapter 2 only and are not required here.

---

## Part C: Locked decisions, voice, and observations for the spine step

**The structure is already contracted.** The execution plan and the blueprint both fix an eleven-section chapter, with equation and table/figure labels already assigned: 4.1 Methodological Overview, 4.2 Prediction Task and Information Set, 4.3 Predictor Design, 4.4 Chronological Evaluation Design, 4.5 Preprocessing and Leakage Controls, 4.6 Model Suite, 4.7 Model Selection and Hyperparameter Search, 4.8 Joint-Output Learning, 4.9 Evaluation Measures, 4.10 Model Interpretation, 4.11 Implementation and Reproducibility. The handoff's Section 7 is a more merged eight-part sketch. These are not in conflict on content; they differ only in grouping. The single open structural decision for the spine step is whether to follow the locked eleven-section contract or the merged sketch. (Per the handoff, I am not proposing the spine here; this is just the one thing the spine will need to settle.)

**Locked substance constraints (will bind the prose):**
- Design only. No RMSE values, no winner, no feature-importance findings. Those are Chapter 5.
- The contrast axis is flexible/nonlinear versus linear, never ML versus non-ML. The ladder runs naive, econometric, regularised-linear, glass-box, boosted-trees, neural, joint.
- The predictive-not-causal boundary is stated cleanly once, with the interpretation caveat attached to the interpretation section.
- MLP and ECM_euribor are full members of the suite, not sidebars.
- Metrics: action-window RMSE primary, all-month RMSE secondary, pooled R-squared, R2_OS versus ZeroChange, and a separately labelled R2_OS versus PolicyLagFE_OLS. No MAE (the code computes MAE but the contract excludes it from the chapter).
- `main.tex` student number is 14167336. `marsopt 0.2.0` is a pinned GitHub-commit build, documented as such with no authorship claim.

**Voice (from Chapter 1 and the style guide):** medium-formal, flowing, third person, short-to-medium connected sentences, transitions opening each paragraph, no em dashes, citations at sentence end with `\citep` in APA, "data" treated as singular, terms defined before use, decimals with a period and thousands with a comma, three-decimal rounding in text. Worked examples are endorsed: the Netherlands NFC +0.13 pp target calculation, the April +0.50 pp policy-lag walkthrough, and the 2023 expanding-window timeline.

**Diagrams to build (Section 8 of the handoff):** a pipeline flow diagram (cleaned panel, feature engineering, per-fold training and selection, refit and pooled out-of-sample evaluation); the expanding-window timeline (an `evaluation_timeline.pdf` already exists in `overleaf_thesis/figures/methodology/` and should be reviewed and regenerated via `src/generate_methodology_chapter_artifacts.py`, which already defines a clean Chapter 3 style); and a model-ladder schematic showing increasing flexibility. All saved to `overleaf_thesis/figures/methodology/`.

**One implementation subtlety worth surfacing now:** both ECM variants include the lagged Euribor level and volatility in the short-run regression, so even ECM_policy carries the funding-cost market features. This is a small but defensible specification point that the model-suite section should state rather than gloss.
