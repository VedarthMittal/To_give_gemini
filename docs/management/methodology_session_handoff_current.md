# Chapter 4 Methodology: Current Handoff (read this first)

**Updated:** 2026-06-21. This supersedes the section ORDER in
`methodology_writing_handoff.md` and `methodology_blueprint.md`. Those remain
correct on substance but their 11-section ordering is OUT OF DATE. The detailed
substance and verified citations live in `methodology_research_phase_note.md` and
`thesis_master_context.md`. Follow the spine below.

## Where things stand

- The Reading and Research Phase is DONE. The model-by-model implementation note
  and the per-method citation check are in
  `docs/management/methodology_research_phase_note.md`. Read it; do not redo it.
- Chapters 1, 2, 3 are locked. Chapter 1 (`01_introduction.tex`) and the prose of
  Chapter 3 (`03_data_and_preprocessing.tex`) are the voice reference.
- Chapter 4 (`overleaf_thesis/04_methodology_and_model_design.tex`) is in progress.
  Written and locked by the author: the opening, Section 1 (Prediction Task and
  Information Set), Section 2 (Predictor Design), and Section 6.2 (the
  expanding-window evaluation, with its figure). Everything else is a clearly
  marked placeholder comment in the file, in order, with scope notes.

## The agreed spine (locked)

Move strictly forward through the life of a prediction. Never double back, never
let a section refer to something not yet introduced. Each section title must
match exactly what its paragraphs say. Use subsections to keep that true.

1. Prediction Task and Information Set  [written]
2. Predictor Design  [written]
3. Preprocessing and Leakage Controls  [TO WRITE, next]
4. The Model Suite, one subsection per model  [TO WRITE]
5. Joint-Output Learning  [TO WRITE]
6. Evaluation: 6.1 metrics, 6.2 expanding window [drafted], 6.3 tuning by nested validation  [partly written]
7. Model Interpretation, methods only  [TO WRITE]
8. Implementation and Reproducibility  [TO WRITE]

Why this order: sections 1-3 build the data the models see; 4-5 introduce the
models; 6 defines the ruler (metrics) and then applies it (window, tuning,
pooling); 7-8 close out. The earlier draft put evaluation before the models and
split preprocessing away from predictors, which broke the flow.

## Section scope notes (what each must and must not contain)

- **3. Preprocessing and Leakage Controls.** Short and GENERAL. Three points:
  missing values are kept and filled inside each fold; variables are rescaled
  using training-fold figures only; country indicators are fixed, not learned.
  Its reason to exist beyond the time-split: the fill values and scaling averages
  are computed from training months only, never the test year. Per-model
  mechanics (which models scale, native missing handling, ECM long-run) live in
  Section 4 with each model, NOT here. No table unless the author asks.
- **4. The Model Suite.** One subsection per model: ZeroChange, PolicyLagFE_OLS,
  the error-correction model (long-run + short-run, policy-rate and Euribor
  variants, fold-specific ECT, both variants carry the Euribor market features in
  the short run), ElasticNet (which is where the 20 interaction terms now live,
  moved out of Predictor Design), EBM, XGBoost and LightGBM together, and the MLP.
  Each gets plain mechanics + governing equation, assumptions, why included, and
  its own hyperparameter grid. Exact configs are in the research-phase note.
- **5. Joint-Output Learning.** Answers SQ3. MultiTaskElasticNet (mixed L2,1 norm)
  on a shared feature set with both targets' lagged level and change; the
  controlled six-step ablation; selection by the mean of the two target RMSEs;
  reported per target.
- **6. Evaluation.** 6.1 metrics first (RMSE primary on action windows, all-month
  secondary, pooled R^2, R2_OS vs ZeroChange and a labelled secondary R2_OS vs
  PolicyLagFE_OLS, no MAE; carries `\label{sec:metrics}`). 6.2 expanding window
  (drafted). 6.3 tuning by nested validation (three inner years Y-3..Y-1, best
  mean action-window RMSE, the 19-observation fallback = one month across 19
  countries, flat policy 2017-2021; refit on full training; the CompactGrid vs
  Optuna vs MARSopt search comparison).
- **7. Model Interpretation.** METHODS ONLY. Findings (SHAP plots, coefficients)
  go to Chapter 5. On the 2025 fold: ElasticNet coefficients + mean absolute
  contribution, SHAP for the trees, EBM term functions; within-model
  normalisation; behaviour-not-cause stated once.
- **8. Implementation and Reproducibility.** Python 3.13.11; seed 42; libraries
  named and cited; saved manifests; requirements-lock; marsopt 0.2.0 pinned-build
  provenance, no authorship claim.

## Figures (built, in overleaf_thesis/figures/methodology/)

- `evaluation_timeline.pdf` -- the expanding window (Section 6.2). In the file.
- `inner_validation.pdf` -- choosing settings for the 2023 fold (for Section 6.3).
- Regenerate both with `src/generate_methodology_chapter_artifacts.py`. Style
  matches Chapter 3 (`src/figures_ch3_recreate.py`). The author wants figures
  rethought from scratch, not inherited; keep captions to two sentences, not a
  paragraph. The old single combined two-panel figure was rejected.

## How the author wants you to work (this matters as much as the content)

- Draft one subsection at a time. Present it, apply every annotation, lock it
  before moving on. Go in order. Do not reorganise across sections unless asked.
- When the author flags a phrase, change ONLY that phrase and show the
  before/after of just that sentence. Do not rewrite the paragraph and introduce
  new problems. (Past failures: dropping a word like "pooling", mixing several
  topics into one paragraph, putting one section's content in another.)
- For any concept that is hard, explain it in plain words in chat and get
  agreement BEFORE writing it into the file.
- Voice rules live in the memory file `thesis-writing-prefs`. Key ones: medium
  formal, flowing not staccato, one idea per sentence, no comma pile-ups, no em
  dashes, name the proper data-science term (the author wanted "look-ahead bias"),
  model-specific detail belongs in the model's own section, every phrase must
  carry a concrete defensible meaning, citations at sentence end with \citep, APA.
- Design only: no RMSE values, no winners, no feature-importance findings. Those
  are Chapter 5.

## Key files

- Chapter: `overleaf_thesis/04_methodology_and_model_design.tex`
- Research-phase note: `docs/management/methodology_research_phase_note.md`
- Voice: `docs/management/writing_style.md`; memory `thesis-writing-prefs`
- Substance: `methodology_research_phase_note.md` (model-by-model detail and
  verified citations), `thesis_master_context.md`, `methodology_blueprint.md`
  (paragraph purposes; ignore its ORDER), `supervisor_feedback_2026_05_21.md`
- Model code: `src/models/` (frozen; do not overwrite). Figures:
  `src/generate_methodology_chapter_artifacts.py`
- Numbers and audits: `outputs/tables/`, `outputs/reports/`
- Bibliography: `overleaf_thesis/BibTeXTemplate.bib` (all method keys verified)
- `main.tex` student number is 14167336.
