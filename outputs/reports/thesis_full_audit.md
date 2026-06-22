# Full Thesis Audit — Deep Scan

**Thesis:** *Nonlinear Interest Rate Pass-Through in the Euro Area: A Machine Learning Approach*
**Author:** Vedarth Mittal — UvA MSc Data Science & Business Analytics (Business Analytics)
**Supervisor:** Prof. dr. S.I. (Ilker) Birbil · **Second reader:** Rob Goedhart
**Audit date:** 2026-06-09
**Auditor scope:** Every substantive file in the repository (manuscript, governance docs,
data pipeline, generated artifacts, requirements references). Excludes `.venv/` (third-party
Python environment) and `.git/`.

## Confidence legend
- **[V]** Directly verified by the auditor against the source file/artifact in this pass.
- **[E]** From the structured exploration sweep; high confidence but not line-verified here.

---

## 1. Overall assessment

The thesis has a **strong, carefully governed foundation** but is **not yet submission-ready**.
The four written chapters (Introduction, Literature Review, Data & Preprocessing, Methodology)
are of good-to-very-good quality: well-structured, results-blind where they should be,
leakage-aware, and — critically — **numerically consistent with the underlying data
artifacts** (Section 4). The principal risks to the grade are (a) three unwritten core
chapters, (b) a front-page identity error, and (c) an unresolved originality/AI-disclosure
statement. None of these is a quality problem with the existing work; they are completeness
and compliance gaps.

**Grade outlook** (against the UvA ASE grading grid, used as historical reference — confirm
the current Canvas rubric):

| Criterion | Existing work | If Ch. 5–7 completed to the same standard |
|---|---|---|
| Research question & originality | 7–8 | 7–8 |
| Literature review | 7–8 | 7–8 |
| Research method | 8–9 | 8–9 |
| Analysis & interpretation of results | n/a (missing) | 7–8 |
| Conclusions | n/a (missing) | 7–8 |
| Presentation & language | 7–8 | 7–8 |
| **As submitted today** | **Insufficient (5–6): 3 core chapters missing** | **Good (7–8) achievable** |

---

## 2. Critical findings (block submission / damage grade)

### C-1. Front-page student number is inconsistent with the signed proposal **[V]**
`overleaf_thesis/main.tex:33` prints **`14167339`**. The signed proposal file is
`docs/references/proposal/Thesis_Proposal_Vedarth_14167336_Signed.pdf` → **`14167336`**.
The two differ in the final digit; at most one is correct. A wrong student number on a graded,
plagiarism-checked submission is a serious, easily-avoided defect.
**Action:** Author confirms the official enrolment number; correct the front page and the
submission filename to match. *Auditor will not guess the correct value.*

### C-2. Three core chapters are empty placeholders **[V]**
`overleaf_thesis/main.tex:86–103`: Ch. 5 *Empirical Results*, Ch. 6 *Robustness and
Interpretation Checks*, Ch. 7 *Conclusions*, and Appendix A are comment-only stubs. Without
them the rubric criteria *Analysis & Interpretation* and *Conclusions* cannot be scored, and
the thesis is ~17 pp vs the 30–40 pp expectation.
**Action:** Draft Ch. 5–7 + Appendix A strictly from the verified artifacts in `outputs/`,
following the project's tutor/editor protocol (Section 7, Tier 2).

### C-3. Statement of Originality is provisional **and currently inaccurate** **[V]**
`overleaf_thesis/main.tex:55–64` carries a `TODO` to insert the official 2025-2026 wording,
and the present text declares: *"I have not used generative AI … to perform substantive
analytical or drafting work."* This conflicts with the project's own documented AI-assisted
workflow (`docs/management/writing_style.md`, `thesis_writing_execution_plan.md`) and the open
"discuss AI disclosure with supervisor" action item (`docs/management/thesis_requirements.md`).
**Action (author + supervisor only):** Obtain the official 2025-2026 declaration from Canvas,
agree the correct AI-use disclosure with the supervisor, and insert it verbatim. *Auditor will
not author or soften this declaration and will not write a false statement.*

---

## 3. Major findings (must address before submission)

### M-1. The headline result must be framed honestly **[V]**
Verified from `outputs/tables/model_performance_{nfc,hh}.csv` (action-window RMSE):
- **NFC:** best = **ElasticNet 0.267**; ZeroChange 0.311; ECM_euribor 0.278; XGBoost 0.288;
  LightGBM 0.284. A **regularised linear** model wins.
- **HH:** best = **PolicyLagFE_OLS 0.123**; ECM_euribor 0.123; ZeroChange 0.144; XGBoost 0.144;
  LightGBM 0.146 (LightGBM has **negative** R²_OS, −0.032).

**Nonlinear/tree ML does not beat linear/econometric baselines.** The results and conclusion
chapters must present this as the finding (per `writing_style.md`), never imply tree-ML
superiority. The current Introduction and Literature Review already avoid that overclaim — good.

### M-2. Proposal-vs-manuscript scope divergences need explicit reconciliation **[V/E]**
- **Sub-RQ 3 dropped:** the signed proposal had a third sub-question (k-means clustering of
  countries vs core/periphery/crisis). The manuscript states only two sub-questions
  (`01_introduction.tex:23–26`). `bonhomme2015` (grouped panel heterogeneity) sits unused in the
  bib — a fossil of the dropped analysis.
- **Bank Lending Survey data** listed in the proposal is not used.
- **Evaluation horizons** changed from "1-/3-/6-month" to action-window vs all-month.
**Action:** Either restore, or explicitly justify each change in-text (and confirm with the
supervisor). Lowest-risk: a short "scope and deviations from the proposal" paragraph in Ch. 3 or 7.

### M-3. Open compliance items require Canvas/supervisor confirmation (do not invent) **[V]**
From `docs/management/thesis_requirements.md`: (a) official 2025-2026 originality wording;
(b) submission deadline + filename convention `Mittal, Vedarth <studentno> MSc DSBA.pdf`;
(c) current grading grid (bundled grid is 2019-20); (d) AI-use disclosure decision.

### M-4. Methodology cautions that must carry into Ch. 5–6 **[V/E]**
All are already documented in `outputs/reports/*` and must be stated plainly when results are written:
- Inner-validation **action-window→all-month RMSE fallback** when a validation year has <19
  action-window rows (`04_methodology…tex:317`); ~83 instances logged. State frequency & effect.
- XGBoost/LightGBM use **compact, pre-specified candidate grids** (`Table 4.3`), not exhaustive
  search; the robustness chapter compares against Optuna/MARSopt. Label honestly.
- **SHAP/EBM interpretation is computed on the final 2025 fold only** (`…tex:411`). State this scope.
- The **MLP underperforms ZeroChange** (negative R²) — present as a failed benchmark, not a peer model.
- The May-2026 **"panel policy fix"** (repaired ECB policy-change calculation; action-window rows
  2,185→2,128) should be documented as a one-line data-correction note.

### M-5. Reproducibility nuance: `marsopt==0.2.0` is not on public PyPI **[E]**
It is a GitHub-commit build (`31af6f5…`). The robustness section must document the exact
commit, and `outputs/reproducibility/requirements-lock.txt` should reference it so the
environment is reconstructable. (Otherwise the environment is well pinned — Python 3.13,
fixed versions, `RANDOM_STATE=42`.)

---

## 4. Cross-consistency verification (numbers in text vs source artifacts) — **PASS** **[V]**

Every figure cited in the Data chapter was diffed against its generating CSV. All match
(text rounded correctly):

| Item | `03_data…tex` | Source CSV | Result |
|---|---|---|---|
| Panel scope (rows/months/cols/dups) | 5,244 / 276 / 23 / 0 | `panel_scope.csv` | ✓ |
| Policy-change months / action-window rows | 46 / 2,128 | `panel_scope.csv` | ✓ |
| Missingness: npl/capital/hhi | 1,380 / 1,308 / 612 | `missingness_with_reason.csv` | ✓ |
| Missingness: targets / loan-to-gdp / hicp / spread / euribor_vol | 499 / 275 / 228 / 210 / 38 | same | ✓ |
| Target dist. (mean/std/min/max ×3) | as printed | `target_distribution_summary.csv` | ✓ |
| Evaluation sample (2,926 / 986 / 1,940 / 13 yr) | as printed | `evaluation_sample.csv` | ✓ |
| Stale flags | 324 npl / 324 capital | pipeline | ✓ |

Citation integrity: **35/35 `\cite` keys in Ch. 1–4 resolve** to `BibTeXTemplate.bib`; no
duplicate keys; data/target equations consistent across Ch. 3 and Ch. 4. **Three uncited bib
entries** (`leroy2016`, `bonhomme2015`, `reimers2025`) — reserve for Ch. 5–7 or remove.

---

## 5. Minor findings (polish)

- **m-1 [V]** Round long float chains to 3 dp in any results tables drawn from `outputs/tables/*.csv`
  (e.g. RMSE `0.26701824…` → `0.267`).
- **m-2 [V]** Grouping-count mismatch: Data chapter describes ~nine conceptual feature groups
  (`03_data…tex:117`), Methodology says "six groups" (`04_…tex:39`). Reconcilable but reword for coherence.
- **m-3 [V]** Structural inconsistency: `01`/`02` contain their own `\chapter{...}`; `03`/`04`
  rely on `\chapter{...}` in `main.tex`. Compiles fine; unify for tidiness.
- **m-4 [E]** Chapter 3 LaTeX spacing: 1 overfull + 8 underfull boxes noted in
  `methodology_validation_report.md`; fix in a whole-manuscript pass.
- **m-5 [V]** Verify `lending_rate_nfc` and `lending_rate_hh` share the same missing rows (both
  480; differenced targets both 499) — the CSV reasons are consistent, but confirm once.
- **m-6 [V]** Front-page `\today` will stamp the compile date; set the final submission date explicitly.

---

## 6. Requirements compliance checklist (vs `docs/references/thesis_guidelines/`) **[V/E]**

| Requirement | Status |
|---|---|
| Front page: logo, title, name, **student no.**, programme, date, supervisor, 2nd reader | ⚠ student no. wrong (C-1) |
| Statement of Originality on separate page | ⚠ provisional + inaccurate (C-3) |
| Scientific-paper structure (intro→theory→data→model→results→conclusion→refs) | ⚠ results/conclusion missing (C-2) |
| Length 30–40 pp | ✗ ~17 pp until Ch. 5–7 added |
| Margins ≥1", 11pt, 1.5 spacing | ✓ `main.tex:1–7` |
| Consistent notation/citations/captions/eq refs | ✓ (Ch. 1–4) |
| Only discussed tables/figures in main text; detail to appendix | ✓ |
| Consistent bibliography style (`apalike`) | ✓ |
| Filename convention for submission | ✗ to set at submission |
| Oral presentation + attend ≥2 others' presentations | ☐ process item, outside repo |

---

## 7. Remediation roadmap

**Tier 1 — safe fixes the auditor can apply directly (no new claims):**
m-1 rounding, m-2/m-3 wording/structure unification, m-4 spacing, the M-2 "deviations from
proposal" paragraph (factual), citing/removing the 3 orphan bib entries, and an explicit
submission date. *C-1 deferred to author (identity); C-3 deferred to author+supervisor.*

**Tier 2 — draft Ch. 5–7 + Appendix A via the project's tutor/editor protocol:**
Numbers quoted exactly from `outputs/tables/`, `outputs/figures/`, `outputs/thesis/`; honest
framing (M-1, M-4); per-section claim ledger; predictive-not-causal language; student reviews
and owns every sentence. No invented citations or results.

**Tier 3 — author / supervisor only (auditor will not fabricate):**
C-1 student number, C-3 originality + AI disclosure, M-3 Canvas confirmations, M-2 supervisor
sign-off on scope deviations.

---

## 8. Verification performed / still to run

- **Done [V]:** read all 4 manuscript chapters + bib line-by-line; cross-checked every data-chapter
  number vs source CSVs (Section 4, all pass); confirmed citation resolution; verified the
  headline results from the model-performance CSVs.
- **To run before sign-off:** full LaTeX compile of `main.tex` (0 unresolved refs, no missing
  graphics, page count, over/underfull boxes); optional spot-reproduction of
  `src/generate_data_chapter_artifacts.py` and `src/models/run_metric_extension.py` vs committed
  outputs; final requirements checklist re-run against the current Canvas rubric.

## 9. Bottom line
The existing thesis is accurate and well-governed; its numbers check out. To reach the highest
defensible grade it needs: (1) the front-page identity fixed, (2) the three empirical/concluding
chapters written from the already-verified results with honest framing, and (3) the
originality/AI-disclosure statement resolved with the supervisor. Quality of the underlying work
is not the limiting factor — completeness and compliance are.
