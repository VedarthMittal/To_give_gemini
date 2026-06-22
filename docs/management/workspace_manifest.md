# Workspace Manifest

**Last updated:** 2026-06-03  
**Status:** Current workspace map after the repository-wide organization audit.

## 1. Source Of Truth

Use these files for current thesis decisions:

| File | Role |
| --- | --- |
| `docs/management/thesis_master_context.md` | High-level thesis context, panel dictionary, and locked research framing. |
| `docs/management/methodology_execution_plan.md` | Implemented modeling contract, leakage rules, metrics, model suite, and extensions. |
| `docs/management/supervisor_feedback_2026_05_21.md` | Worked examples and supervisor-follow-up decisions. |
| `outputs/reports/extension_suite_audit.md` | Final scalar and extension verification summary. |
| `docs/management/thesis_writing_execution_plan.md` | Writing workflow and chapter plan. |
| `docs/management/thesis_requirements.md` | Evidence-labelled UvA requirements audit. |
| `docs/management/workspace_inventory.csv` | Machine-readable inventory of all curated workspace files outside `.venv/`. |

`docs/management/methodology_blueprint.md` remains a concise literature map. It
is not the execution contract.

## 2. Active Data

| Path | Role |
| --- | --- |
| `data/raw/` | Downloaded source data. |
| `data/processed/panel.csv` | Current repaired 19-country monthly panel for 2003-01 to 2025-12. |
| `src/data/` | Download and preprocessing scripts. |
| `outputs/reports/panel_fix_audit.md` | Policy-rate-repair and stale-flag audit. |
| `outputs/reports/raw_nfc_source_review.md` | Review of unusual Malta and Ireland NFC observations against ECB source levels. |

The pre-repair panel snapshot is archived at
`archive/data_snapshots/panel_before_policy_fix_2026_04_26.csv`.

## 3. Active Modeling

| Path | Role |
| --- | --- |
| `src/models/run_modeling_pipeline.py` | Frozen scalar pipeline. |
| `src/models/run_metric_extension.py` | Supplementary `R^2` and `R2_OS` metrics. |
| `src/models/run_feature_comparison.py` | ElasticNet coefficient, contribution, SHAP, and EBM comparison. |
| `src/models/run_xgb_tuning_extension.py` | Optuna and MARSopt XGBoost robustness analysis. |
| `src/models/run_mlp_extension.py` | Scalar MLP robustness analysis. |
| `src/models/run_multioutput_extension.py` | Joint-output ElasticNet and joint-MLP robustness analysis. |
| `src/models/run_extension_suite_audit.py` | Final extension verification audit. |
| `src/models/run_environment_report.py` | Reproducibility environment report. |

Current generated model results live in:

| Path | Contents |
| --- | --- |
| `outputs/tables/` | Audited scalar, extension, panel-fix, and source-review tables. |
| `outputs/figures/` | Current model-performance, EBM, SHAP, and coefficient-comparison figures. |
| `outputs/reports/` | Current verification and methodology audit reports. |
| `outputs/reproducibility/` | Exact installed-package lock. |

## 4. Manuscript And References

| Path | Role |
| --- | --- |
| `overleaf_thesis/` | Current LaTeX manuscript workspace. |
| `outputs/thesis/data_chapter/` | Current repaired-panel data-chapter artifacts. |
| `docs/supervision/` | Final supervision-meeting decks. |
| `docs/references/literature/` | Local copies of selected academic papers. |
| `docs/references/proposal/` | Signed thesis proposal. |
| `docs/references/thesis_guidelines/` | Bundled UvA templates and guidance. |
| `docs/references/prior_theses/` | Prior-thesis examples and analysis notes. |
| `docs/references/coursework/` | Background coursework retained for reference. |

## 5. Historical Material

Historical files are preserved but separated from live work:

| Path | Meaning |
| --- | --- |
| `archive/legacy_code/` | Superseded notebooks, generators, and old XGBoost experiment. |
| `archive/raw_data_unused/` | Downloaded raw files that do not feed the final panel. |
| `archive/manuscript_snapshots/` | Earlier Overleaf zip snapshots. |
| `archive/data_snapshots/` | Earlier data snapshots retained for provenance. |
| `outputs/archive/legacy_eda_2026_04_19/` | First exploratory EDA generation. |
| `outputs/archive/legacy_eda_2026_04_26/` | Pre-final-panel EDA generation. |
| `outputs/archive/legacy_modeling_2026_05_17/` | Pre-audit modeling outputs. |
| `outputs/archive/presentation_builds/` | Historical slide-build workspaces. |

Do not use archived code as an active entry point or archived outputs as thesis
results.

## 6. Cleanup Performed

The organization audit removed:

1. The duplicate obsolete `venv/` environment. `.venv/` is the retained
   working environment.
2. Temporary PDF-extraction scripts, extracted text, and empty modeling logs
   under `temp/`.
3. Python `__pycache__/` files under active source code.
4. Empty unused directories: `data/external/`, `data/interim/`, and
   `outputs/models/`.
5. Empty presentation-build `node_modules/` directories.
6. A Microsoft Office lock file and a local prior-thesis `.claude/` settings
   folder.

The audit also moved redundant or unused data-download experiments to
`archive/legacy_code/data_downloads/` and raw files not consumed by the final
panel to `archive/raw_data_unused/`.

## 7. Inventory Scope

`docs/management/workspace_inventory.csv` records 394 files outside `.venv/`:

| Status | Files |
| --- | ---: |
| Active | 219 |
| Archived | 138 |
| Reference only | 37 |

The retained `.venv/` runtime is intentionally aggregated rather than expanded
into the inventory. It contains 35,805 dependency files and is ignored by
version control.

## 8. Open Submission Actions

The workspace is organized, but these are intentionally not guessed:

1. Obtain the exact 2025-2026 originality statement from Canvas or the
   programme and replace the provisional text in `overleaf_thesis/main.tex`.
2. Confirm the applicable Canvas submission deadline and filename convention.
3. Confirm whether Canvas provides a newer grading grid than the bundled
   2019-2020 file.
4. Confirm the desired disclosure of generative-AI assistance with the
   supervisor and programme policy.
