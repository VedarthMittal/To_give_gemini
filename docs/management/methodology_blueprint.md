# Chapter 4 Paragraph Blueprint

> **Section ORDER superseded (2026-06-21).** The chapter now follows the
> 8-section spine in `methodology_session_handoff_current.md`. The paragraph
> purposes below remain a useful reference, but the 4.1 to 4.11 ordering is out
> of date.

**Last updated:** 2026-06-12  
**Manuscript:** `overleaf_thesis/04_methodology_and_model_design.tex`

This blueprint records the purpose of each paragraph and the placement of
methodological objects in the final integrated chapter.

## 4.1 Methodological Overview

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Define the full model comparison and introduce scalar and joint prediction. | Thesis design |
| P2 | State the information, chronology, and interpretation principles. | Chapter 3; panel-evaluation design |

## 4.2 Prediction Task and Information Set

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Define the country-month unit and the two targets. | Chapter 3 cross-reference |
| P2 | Formalise the prediction function. | Equation `eq:prediction_function` |
| P3 | Define scalar and joint information sets. | Feature allowlists |
| P4 | Separate action-window scoring from prediction inputs. | Modeling audits |

## 4.3 Predictor Design

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Connect Chapter 2 mechanisms to the predictor groups. | Table `tab:predictor_design` |
| P2 | Define policy-rate lags 0--3. | Equation `eq:policy_lags` |
| P3 | Explain how the lags span the action window. | de Bondt; Kok Sorensen and Werner |
| P4 | Define the 20 controlled ElasticNet interactions. | Active feature builder |
| P5 | State timing and allowlist exclusions. | Chapter 3; model audit |

Table `tab:predictor_design` summarises the six feature families after the prose
has explained their timing logic.

## 4.4 Chronological Evaluation Design

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Explain why random row splitting is unsuitable. | Cerqua et al. |
| P2 | Define the 13 outer folds. | Tashman; outer-fold audit |
| P3 | Define the three inner validation years. | Figure `fig:evaluation_timeline` |
| P4 | Define the action-window fallback rule. | `MIN_ACTION_VALIDATION_OBS=19` |
| P5 | Explain refitting and pooled outer predictions. | Prediction manifests |
| P6 | Clarify conditional one-month-ahead interpretation. | Feature timing implementation |

Figure `fig:evaluation_timeline` shows representative outer folds and the
complete inner design for the 2023 test fold.

## 4.5 Preprocessing and Leakage Controls

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | State the fold-specific transformation rule. | Table `tab:fold_processing` |
| P2 | Explain model-specific missing-value handling. | Official implementation documentation |
| P3 | Clarify the limited role of country indicators. | Panel methodology |
| P4 | Explain fold-specific ECM estimation. | ECM audit |

## 4.6 Model Suite

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| Opening P1 | Explain the progressive-flexibility comparison. | Table `tab:model_suite` |
| Benchmark P1 | Define `ZeroChange`. | Equation `eq:zero_change` |
| Benchmark P2 | Explain its role. | Thesis argument |
| Benchmark P3 | Define `PolicyLagFE_OLS`. | Equation `eq:policy_ols` |
| Benchmark P4 | Interpret the country intercept and restricted feature set. | Implementation |
| Benchmark P5 | Introduce the ECM level relationship. | Equation `eq:ecm_long_run` |
| Benchmark P6 | Define the short-run ECM. | Equation `eq:ecm_short_run` |
| Benchmark P7 | Explain the available controls and lagged deviation. | de Bondt; Kok Sorensen and Werner |
| Benchmark P8 | Distinguish policy-rate and Euribor ECMs. | de Bondt; Kok Sorensen and Werner; Illes et al. |
| ML P1 | Define ElasticNet. | Equation `eq:elasticnet`; Zou and Hastie |
| ML P2 | Define EBM. | Equation `eq:ebm`; Nori et al. |
| ML P3 | Define boosted-tree comparators. | Chen and Guestrin; Ke et al. |
| ML P4 | Define scalar and joint shallow MLPs. | scikit-learn documentation |

## 4.7 Model Selection and Hyperparameter Search

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | State nested selection and compact candidate logic. | Table `tab:compact_candidates` |
| P2 | Record fixed EBM and boosted-tree fitting controls. | Active pipeline |
| P3 | Define MLP candidates, optimiser settings, and seeds. | MLP audit |
| P4 | Introduce CompactGrid, Optuna, and MARSopt. | Akiba et al.; MARSopt documentation |
| P5 | Define the common search space and equal-budget comparison. | Tuning audit |

## 4.8 Joint-Output Learning

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Define joint-eligible rows and the shared feature set. | Multi-output implementation |
| P2 | Explain the controlled six-step sequence. | Table `tab:joint_design` |
| P3 | Formalise MultiTaskElasticNet. | Equation `eq:multitask_elasticnet` |
| P4 | Explain the mixed norm and implementation. | Liu et al.; scikit-learn documentation |
| P5 | Define training-fold target scaling. | Multi-output audit |
| P6 | Define joint candidate selection and target-specific reporting. | Multi-output tuning code |

## 4.9 Evaluation Measures

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Define RMSE. | Equation `eq:rmse` |
| P2 | Establish action-window and all-month roles. | Thesis design |
| P3 | Define pooled `R^2`. | Equation `eq:r2` |
| P4 | Define benchmark-relative `R2_OS`. | Equation `eq:r2_os` |
| P5 | Explain the two benchmarks and target-specific reporting. | Metric extension |

## 4.10 Model Interpretation

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Fix the interpretation sample to the 2025 fold. | Interpretation audit |
| P2 | Define ElasticNet coefficient and contribution views. | Equation `eq:linear_contribution` |
| P3 | Define SHAP and EBM outputs. | Lundberg and Lee; Nori et al. |
| P4 | State within-model normalisation and correlated-feature limitation. | Feature comparison audit |

## 4.11 Implementation and Reproducibility

| Paragraph | Purpose | Supporting object |
| --- | --- | --- |
| P1 | Name the runtime, packages, and seeds. | Environment report |
| P2 | Explain modular audited implementation and saved records. | Source tree and output manifests |
| P3 | Point to exact versions and appendix diagnostics. | Requirements lock and audits |

## Connected Manuscript Changes

- The Introduction now contains a third joint-modelling subquestion.
- The Introduction uses house-purchase lending rates for the comparison target.
- The thesis roadmap now places discussion, limitations, and future research in
  Chapter 6.
- `main.tex` no longer declares a standalone robustness chapter.
