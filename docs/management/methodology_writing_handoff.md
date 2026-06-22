# Methodology Chapter (Chapter 4) — Writing Handoff

**Read this entire file before doing anything. Then obey Section 0.**

This is the starting instruction for a new session that will draft Chapter 4,
"Methodology and Model Design," of Vedarth's UvA MSc thesis. The author has never
written a methodology chapter, and the first attempt at one failed because it produced
a quick structural outline instead of doing the underlying work. This version exists to
prevent that. Work slowly. The quality of this chapter depends entirely on reading the
code and researching the methods before writing.

---

## 0. The rule that overrides everything

Do not propose a spine, a structure, a table, or a single line of prose until you have
completed the Reading and Research Phase in Section 3 and written up its output. A
methodology chapter is where command of the methods is demonstrated, and that command
can only come from reading the actual model code and the canonical method references
first. A spine produced quickly, by reshuffling the existing skeleton, is the exact
failure to avoid. If you find yourself proposing structure before you have read the
code, stop.

---

## 1. What a methodology chapter actually is (calibrate to this)

- It **explains the methods**. It does not restate the modelling plan, and it does not
  repeat Chapter 3. Reference Chapter 3 briefly for the data and move on to the models.
- **Every model in the suite gets its own treatment**: what it is and how it works, with
  its governing equation; its assumptions; why it suits this prediction problem; and
  exactly how it was configured and trained here, taken from the code. The ten models
  are ZeroChange, PolicyLagFE_OLS, ECM_policy, ECM_euribor, ElasticNet, EBM, XGBoost,
  LightGBM, MLP, and MultiTaskElasticNet.
- The input work is **feature engineering** (lag construction, interaction terms, the
  allowlist, scaling), not "data preprocessing." Data construction was Chapter 3;
  Chapter 4 turns that cleaned panel into the matrix the models actually see.
- The **experimental design** (expanding-window evaluation, nested validation,
  action-window scoring, leakage controls) is argued rigorously, not just stated.
- It **uses diagrams**. See Section 8. A methodology chapter without a pipeline diagram
  and an evaluation-timeline diagram is incomplete.
- **Design only. No results.** RMSE values, which model won, feature-importance findings
  all belong in Chapter 5. Chapter 4 defines the methods and the measures, not the
  outcomes.

---

## 2. Current state of the thesis

- Chapters 1, 2, and 3 are written and locked: `overleaf_thesis/01_introduction.tex`,
  `02_literature_review.tex`, `03_data_and_preprocessing.tex`. Chapter 1 and the prose
  of Chapter 3 are the voice reference.
- Chapter 4 (`overleaf_thesis/04_methodology_and_model_design.tex`) is an empty
  placeholder; rebuild from scratch. The `\chapter` and `\label{chap:mod}` are in
  `main.tex`. Chapter 3 already forward-refers to Chapter 4 for the predictor lags and
  the expanding-window evaluation, so those promises must be honoured.
- Chapters 5 to 7 are not written.

---

## 3. Reading and Research Phase (mandatory, do this first, and write it up)

This phase is the gate. Its written output, a model-by-model implementation note and a
per-method reference check, must exist before you propose a spine. Show this work to the
author.

**A. Read the code and document exactly how each model was built (the truth of what was
done).** Read carefully, not skimming:

- `src/models/run_modeling_pipeline.py` — the core scalar pipeline (52 KB). This is the
  most important file. It contains the feature engineering, the definitions of the
  benchmark and scalar ML models, the expanding-window loop, the nested inner
  validation, the leakage handling, and the scoring. Read all of it.
- `src/models/extension_utils.py` — shared utilities used across the extensions.
- `src/models/run_mlp_extension.py` — the shallow neural-network model and its seeds.
- `src/models/run_xgb_tuning_extension.py` — the XGBoost search comparison (CompactGrid
  versus Optuna versus MARSopt).
- `src/models/run_multioutput_extension.py` — the joint-output models, including
  MultiTaskElasticNet and the controlled ablation.
- `src/models/run_feature_comparison.py` — the interpretation work (coefficients, SHAP,
  EBM term functions).
- `src/models/run_metric_extension.py` and `src/models/run_environment_report.py` — the
  evaluation metrics and the reproducibility report.
- `src/data/preprocess.py` — to see precisely where Chapter 3 data construction ends and
  Chapter 4 feature engineering begins.

Produce a written note covering, for each of the ten models: the exact feature set it
uses, how it is estimated or trained, its hyperparameters or search, and any
model-specific handling (missing values, scaling, fixed effects, the ECM long-run term,
target scaling for the joint model). Cross-check the feature sets and hyperparameters
against `outputs/tables/model_feature_sets.csv` and `outputs/tables/model_hyperparameters.csv`,
and read the audits in `outputs/reports/`: `modeling_audit.md`, `multioutput_audit.md`,
`mlp_audit.md`, `xgb_tuning_audit.md`, and `feature_comparison_audit.md`.

**B. Research each method against its canonical reference.** For every method, be able to
state, in one honest sentence, how it works and why it suits a small, noisy, correlated
macro-financial panel. Confirm the citation key exists in
`overleaf_thesis/BibTeXTemplate.bib` and re-check its APA correctness. Do not cite
anything you have not verified. The methods and the likely keys (verify each):
ElasticNet (`zou2005`), XGBoost (`chen2016`), LightGBM (`ke2017`), the explainable
boosting machine (`nori2019` or the InterpretML documentation), SHAP (`lundberg2017`),
the error-correction pass-through tradition (`deBondt2002`, `kok2006`), machine learning
for prediction and its evaluation (`mullainathan2017`, `athey2019`, `medeiros2021`),
forecast-stability and leakage-aware evaluation (`giacomini2009`, `tashman2000`, and the
panel-leakage reference if one is in the bib), the multi-task mixed-norm estimator and
the scikit-learn implementations of it and of the MLP, Optuna (`akiba2019`), and MARSopt.
The citation-status section of `docs/management/thesis_writing_skeleton.md` records which
keys were already verified and which still need checking; honour it.

**C. Read for voice and for the locked design decisions.** Read Chapters 1 and 3 and
`docs/management/writing_style.md` for voice. Read the locked methodology decisions in
`docs/management/methodology_execution_plan.md` (the contract), `methodology_blueprint.md`,
`methodology_claim_ledger.md`, `methodology_validation_report.md`,
`thesis_master_context.md`, and `supervisor_feedback_2026_05_21.md` (worked examples,
metric policy, expanding-window timeline, joint-output decisions).

Only when A, B, and C are written up do you move on.

---

## 4. The writing process (follow exactly)

1. After the Reading and Research Phase, propose a plain-language spine (ordered points,
   no styling) and get the author's approval. Do not write prose before approval.
2. Draft one subsection at a time. Polish it for internal flow and hand-off to the next,
   present it, apply every annotation, and lock it before moving on. Never dump several
   subsections at once.
3. The author annotates inline: `[square brackets]` for word and line edits,
   `{curly braces}` for paragraph or section thoughts. Apply every mark and say how each
   was handled. Cut content he questions rather than defending it.
4. Keep a per-subsection claim ledger mapping each claim to the code, a verified source,
   or an `outputs/` number.
5. Expect many iterations. The author reviews closely and values clarity above all. If a
   sentence is unclear to him, it is unclear. Explain concepts plainly when asked, before
   redrafting.

---

## 5. Voice and register (match Chapter 1 and the author's own 3.4 rewrite)

Medium-formal academic register: clear and formal, flowing rather than choppy, never
dense or jargon-heavy. Concrete markers from the author's own writing:

- Flowing, medium-length sentences with subordinate-clause and connector openers
  ("Although...", "However, because...", "Consequently,", "Accordingly,", "For example,").
- Formal verbs and precise terms; justifications woven into the sentence.
- Treat "data" as singular. Colons are fine when introducing an explanation or example.
- No em dashes, ever. Citations at the end of the sentence with `\citep`, APA style.
- Define a term before using it, and tie technical names to plain ones.
- Avoid both rejected extremes: too short and childish, and too dense and nominalised.
- Numbers: period for the decimal, comma for thousands; round to three decimals in text.

---

## 6. Substance and honest framing (do not violate)

- Added flexibility and nonlinearity do NOT improve prediction. The contrast axis is
  flexible/nonlinear versus linear, never "machine learning versus non-machine-learning."
  ElasticNet is a linear ML model. Present this confidently as the finding (in later
  chapters); in Chapter 4 it shapes how the model ladder is framed, from naive to
  nonlinear.
- The study is predictive, not causal. State this boundary cleanly once in the chapter.
  Interpretation describes how the trained models behave, not what causes lending rates
  to move; that is the chapter's one interpretation-specific caveat.

---

## 7. Proposed content structure (a starting point to pressure-test after the reading
phase, organised around the methods, not the old 4.1 to 4.11 reshuffle)

- Opening (unnumbered): the design principles, the single predictive-not-causal
  statement, and a preview of the model ladder from naive to nonlinear to joint.
- 4.1 Prediction task and notation: the country-month unit, the two targets, the fitted
  one-month-ahead function and information set. Brief; reference Chapter 3, do not repeat
  it.
- 4.2 Feature engineering: the policy-rate change and its lags (with the April +0.50 pp
  worked example), the lagged target history, the controlled ElasticNet interaction
  terms, the allowlist, and per-model scaling. This is what the models see.
- 4.3 The model suite, with each model or tight group given its own subsection, and for
  each one its mechanics and equation, assumptions, reason for inclusion, and exact
  configuration: the naive baseline (ZeroChange); the econometric benchmarks
  (PolicyLagFE_OLS, then the ECM in its policy-rate and Euribor variants); the
  regularised linear ML model (ElasticNet); the glass-box model (EBM); the boosted trees
  (XGBoost and LightGBM); the neural comparator (MLP); and the joint-output model
  (MultiTaskElasticNet).
- 4.4 Experimental design: why a random split leaks in a panel, the thirteen expanding
  folds, the nested inner validation and the small-fold fallback, refit-and-pool, and the
  leakage controls. With the pipeline and timeline diagrams.
- 4.5 Hyperparameter selection: the candidate grids and the Optuna-versus-MARSopt search
  comparison for XGBoost.
- 4.6 Evaluation measures: RMSE (action-window primary, all-month secondary), pooled
  R-squared, and benchmark-relative R2_OS; no MAE.
- 4.7 Interpretation methods: fixed to the final 2025 fold; ElasticNet coefficients, SHAP
  for the trees, EBM term functions; behaviour not causation.
- 4.8 Implementation and reproducibility.

---

## 8. Diagrams to build (not optional)

A methodology chapter communicates through diagrams. Build at least:

- A **pipeline flow diagram**: the cleaned Chapter 3 panel, then feature engineering,
  then per-fold training and hyperparameter selection, then refit and pooled
  out-of-sample evaluation.
- The **expanding-window timeline**: an `evaluation_timeline.pdf` already exists in
  `overleaf_thesis/figures/methodology/`; review it, and improve or regenerate it via
  `src/generate_methodology_chapter_artifacts.py`.
- A **model-ladder schematic**: naive, econometric, regularised linear, glass-box,
  boosted trees, neural, joint, arranged to show increasing flexibility.

Generate diagrams with a script under `src/`, save them to
`overleaf_thesis/figures/methodology/`, and match the clean figure style used in
Chapter 3 (see `src/figures_ch3_recreate.py`).

---

## 9. Key locations

- Locked chapters and voice reference: `overleaf_thesis/01_introduction.tex`,
  `02_literature_review.tex`, `03_data_and_preprocessing.tex`.
- Chapter to write: `overleaf_thesis/04_methodology_and_model_design.tex`.
- Model code: `src/models/` (see Section 3A). Data and feature boundary:
  `src/data/preprocess.py`. Artifact and figure scripts:
  `src/generate_methodology_chapter_artifacts.py`, `src/figures_ch3_recreate.py`.
- Numbers and audits: `outputs/tables/`, `outputs/reports/`. Reproducibility:
  `outputs/reproducibility/`.
- Bibliography: `overleaf_thesis/BibTeXTemplate.bib`. Writing standard:
  `docs/management/writing_style.md`.
- The frozen scalar pipeline must not be overwritten; regenerate only the methodology
  figures and tables.

---

## 10. Compliance notes (author and supervisor only)

- `main.tex` prints the correct student number 14167336; do not propagate the old
  14167339 from some older files.
- `marsopt 0.2.0` is a pinned GitHub-commit build; document it as such, with no broader
  authorship claim.
- The Statement of Originality wording and AI-disclosure line are still to be finalised.

---

## 11. First actions, in order

1. Complete the Reading and Research Phase (Section 3) and write up the model-by-model
   implementation note and the per-method reference check. Do not skip this.
2. Read the locked chapters and the writing-style guide for voice.
3. Propose a content-organised spine, pressure-testing Section 7, and get approval.
4. Plan the diagrams in Section 8.
5. Only then draft, one subsection at a time, in the voice of Section 5, design only.
