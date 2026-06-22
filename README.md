# Euro-Area Interest-Rate Pass-Through Thesis

This workspace contains the curated panel, reproducible modeling pipelines,
audited results, thesis drafts, and supporting references for Vedarth Mittal's
MSc Data Science and Business Analytics thesis at the University of Amsterdam.

## Start Here

Read these files in order:

1. `docs/management/thesis_master_context.md`
2. `docs/management/methodology_execution_plan.md`
3. `docs/management/workspace_manifest.md`
4. `outputs/reports/extension_suite_audit.md`

The active manuscript is in `overleaf_thesis/`.

## Workspace Map

| Path | Purpose |
| --- | --- |
| `data/raw/` | Downloaded source data. |
| `data/processed/panel.csv` | Current curated country-month panel. |
| `src/data/` | Download and preprocessing scripts. |
| `src/models/` | Active scalar and extension modeling pipelines. |
| `outputs/tables/` | Current audited model and panel-fix tables. |
| `outputs/figures/` | Current modeling figures. |
| `outputs/reports/` | Current audit reports. |
| `outputs/thesis/data_chapter/` | Thesis-facing data-chapter artifacts. |
| `docs/management/` | Source-of-truth planning and handoff documents. |
| `docs/references/` | Literature, UvA guidance, coursework, and prior-thesis references. |
| `docs/supervision/` | Submitted supervision-meeting decks. |
| `archive/` | Preserved historical snapshots and superseded code. |
| `outputs/archive/` | Preserved historical generated outputs and build workspaces. |

Do not quote results from either archive directory as current thesis results.

## Environment

The working environment is `.venv/`. Exact installed versions are recorded in
`outputs/reproducibility/requirements-lock.txt`.

To recreate a standard environment in Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

For the exact MARSopt source reference used for reproducibility, read
`outputs/reports/reproducibility_environment_report.md`.

## Main Commands

```powershell
.\.venv\Scripts\python.exe src\data\preprocess.py
.\.venv\Scripts\python.exe src\models\run_modeling_pipeline.py
.\.venv\Scripts\python.exe src\models\run_metric_extension.py
.\.venv\Scripts\python.exe src\models\run_feature_comparison.py
.\.venv\Scripts\python.exe src\models\run_xgb_tuning_extension.py
.\.venv\Scripts\python.exe src\models\run_mlp_extension.py
.\.venv\Scripts\python.exe src\models\run_multioutput_extension.py
.\.venv\Scripts\python.exe src\models\run_extension_suite_audit.py
```

The scalar pipeline is frozen. Extensions are separate robustness analyses and
must not overwrite the frozen scalar outputs.
