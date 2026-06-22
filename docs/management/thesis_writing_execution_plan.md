# Thesis Writing Execution Plan

**Last updated:** 2026-06-02  
**Purpose:** Source-of-truth plan for rewriting the thesis text at UvA MSc level while keeping Vedarth as the principal author who can defend every sentence.

This document is for a dedicated writing chat. It should be read together with:

- `docs/management/thesis_master_context.md`
- `docs/management/methodology_execution_plan.md`
- `docs/management/supervisor_feedback_2026_05_21.md`
- `outputs/reports/extension_suite_audit.md`
- `overleaf_thesis/01_introduction.tex`
- `overleaf_thesis/02_literature_review.tex`
- `overleaf_thesis/03_data_and_preprocessing.tex`
- `overleaf_thesis/BibTeXTemplate.bib`

---

## 1. Writing Objective

The immediate task is to rewrite and strengthen the first three substantive thesis sections:

1. Introduction
2. Literature review / theoretical background
3. Data and preprocessing

The writing must reflect the corrected thesis design, but it should not reveal final empirical results in the introduction. The introduction should be written as the start of the thesis: it motivates the problem, states the research question, previews the empirical strategy, and explains the chapter structure. Results belong in the results chapter and conclusion.

The writing must not inherit old claims from early drafts, especially claims that tree-based ML is the main expected winner or that the pass-through mechanism is "fundamentally broken."

The writing goal is not to sound impressive. The goal is to be accurate, specific, defensible, and clear.

---

## 2. UvA Rules and Constraints

The university guidance implies the following writing rules:

| Requirement | Practical Writing Rule |
| --- | --- |
| Thesis should be a scientific paper | Use clear sections, precise research question, methods, data, results, references. |
| Typical length is 30-40 pages | Keep the introduction around 2 pages; do not let literature review become a dumping ground. |
| Literature review must position the research | Review papers by argument and gap, not as a list of summaries. |
| Method and data must be replicable | Every data source, transformation, target, and split must be documented. |
| Results must be interpreted | Do not only report RMSE values; explain what they imply and what they do not imply. |
| AI use requires accountability | Vedarth must understand and be able to defend every sentence. |

The bundled local requirements file contains a 2024-2025 originality statement
and explicitly says it must be updated for 2025-2026. The exact current wording
must be obtained from Canvas or the programme before submission. Therefore the
writing workflow must preserve student ownership and keep a clear audit trail:

1. AI produces structured drafts and claim maps.
2. Vedarth reads, annotates, edits, and approves.
3. Every paragraph has a clear source or empirical basis.
4. No invented citations, no vague "studies show" claims.

---

## 3. Lessons from Old UvA Theses

The old-thesis analysis points to a clear writing standard.

### Emulate

1. **Argument chains, not paper summaries.** Each cited paper should explain why a design choice or variable matters for this thesis.
2. **Mechanism-first writing.** Explain monetary transmission, pass-through, frictions, and predictive modeling before discussing results.
3. **Pre-committed limitations.** Discuss predictive-not-causal framing and data limitations in methodology/data sections, not only at the end.
4. **Unexpected results are not hidden.** If nonlinear ML does not dominate, make that a finding rather than an embarrassment.
5. **Narrative in main text, detail in tables/appendix.** Main text should interpret; appendices can hold full model tables.

### Avoid

1. Overclaiming causality from observational models.
2. Reporting robustness checks that do not test the conclusion.
3. Listing papers one after another without synthesis.
4. Using proxy variables without explaining limitations.
5. Hiding null or counterintuitive findings.

---

## 4. Current Draft Diagnosis

### Introduction

Strengths:

- The motivation is clear.
- The reader can understand why euro-area pass-through matters.
- The XAI/predictive-not-causal boundary is already partly present.

Required fixes:

- Replace "fundamentally broken" with a more precise phrase such as "incomplete and heterogeneous."
- Replace "nonlinear ML models can outperform" framing with "this thesis tests whether." The introduction can state the ambition, not the result.
- Do not say the study isolates the 2022-2024 tightening cycle as the out-of-sample test set. The final evaluation uses annual expanding windows from 2013 to 2025.
- Replace "tree-based machine learning models" in the subquestion because the best final NFC model is ElasticNet and the suite includes both linear and nonlinear ML.
- Remove the planned "panel Granger causality tests" unless they are actually implemented and used.
- Update the chapter roadmap to match the final thesis structure.
- Fix encoding artifacts such as `modelâ€™s`.
- Keep the introduction close to two pages.
- Do not include a blunt paragraph saying "this is not causal." The introduction should frame the study as predictive benchmarking. The causal boundary can be handled precisely in the methodology, interpretation, and limitations sections.

### Literature Review

Strengths:

- Good intended structure: ZLB, frictions, tightening cycle, ML, gap.
- Includes several important papers already.
- Correctly starts to separate predictive association from causality.

Required fixes:

- Remove stray line numbers (`3`, `4`, `6`, etc.).
- Reduce overclaiming: "guarantee transparency" should become "improve transparency" or "support interpretation."
- Be careful with "tree-based algorithms are superior" because final results do not show this. The literature can say tree-based methods are often strong in macro forecasting, but this thesis tests that claim in a small panel pass-through setting.
- The gap should not claim "no study" unless verified. Use safer wording: "I do not find a study that combines..."
- Add literature for predictive ML versus causal inference and panel/time-aware evaluation.
- Add pass-through timing literature to justify policy lags and ECM.

### Data and Preprocessing

Strengths:

- Already close to thesis-ready.
- Correctly documents the 23-column panel, policy timing, stale flags, missingness, and evaluation sample.
- Uses precise numbers.

Required fixes:

- Ensure it appears in the correct chapter order.
- Add a short paragraph explaining why the World Bank variables are kept despite annual/stale limitations.
- Add a table footnote or text note that `is_action_window` is for scoring and reporting, not as a predictive shortcut.
- Make sure all source citations are official and complete.

---

## 5. Updated Thesis Narrative

The thesis should tell this story:

1. Euro-area monetary policy is common, but lending-rate adjustment is country- and borrower-specific.
2. The pass-through literature models this dynamic with econometric tools such as ECMs and finds incomplete/delayed/heterogeneous adjustment.
3. Structural frictions such as balance-sheet impairment, sovereign stress, market concentration, and funding costs are plausible predictors of heterogeneity.
4. ML offers flexible predictive tools, but it does not provide causal identification.
5. The thesis therefore asks a predictive question: can nonlinear ML improve pseudo-out-of-sample forecasts of monthly lending-rate adjustments relative to linear/econometric baselines?
6. In the scalar results, nonlinear ML does not dominate. ElasticNet performs
   best for NFC, while a simple policy-lag fixed-effect OLS performs best for
   household rates.
7. In the joint-output extension, `MultiTaskElasticNet` improves both targets;
   the target-scaled variant further improves household RMSE. This is a
   predictive extension, not a causal decomposition.
8. These are valid findings. They suggest that, in this small macro panel,
   regularized structure generalizes better than unconstrained nonlinear
   complexity.

The introduction should cover points 1 to 5 only. Points 6 and 7 belong in the results and conclusion chapters.

---

## 6. Citation Map

Every citation must have a job. Do not cite papers just to increase the reference count.

### Core Pass-Through Literature

| Source | Use |
| --- | --- |
| de Bondt (2002) | Dynamic pass-through, one-month pass-through incomplete, ECM logic. |
| Kok Sorensen and Werner (2006) | Cross-country euro-area bank-rate pass-through benchmark and ECM tradition. |
| Belke, Beckmann, and Verheyen (2013) / Verheyen (2013) | Nonlinear/asymmetric pass-through literature. |
| Holton and Rodriguez d'Acri (2018) | Balance-sheet and country conditions after the euro-area crisis. |
| Altavilla, Canova, and Ciccarelli (2020) | Heterogeneous bank lending rates and bank balance-sheet characteristics. |
| Illes, Lombardi, and Mizen (2019) | Policy-rate vs bank-funding-cost divergence. |
| Leroy and Lucotte (2016) | Banking competition/concentration and pass-through. |

### ZLB, Bank Profitability, and Transmission

| Source | Use |
| --- | --- |
| Heider, Saidi, and Schepens (2019) | Negative rates, deposit-rate lower bound, bank lending behavior. |
| Borio and Gambacorta (2017) | Bank lending channel in low/negative interest rate environments. |
| Altavilla, Boucinha, and Peydro (2018) | Monetary policy and bank profitability in low-rate environment. |

### Recent Tightening Cycle

| Source | Use |
| --- | --- |
| Reimers and Michaelis (2025) | 2022-2025 aggregate lending-rate gap, pricing vs composition effects. |
| ECB official statistics / Economic Bulletin material | Factual description of policy-rate path and lending-rate environment. |

### Machine Learning and Econometrics

| Source | Use |
| --- | --- |
| Mullainathan and Spiess (2017) | Prediction versus causal/parameter estimation distinction. |
| Athey and Imbens (2019) | ML methods in economics and caution about task framing. |
| Medeiros et al. (2021) | ML in macro forecasting and out-of-sample evaluation. |
| Cerqua, Letta, and Pinto (2025) | Panel-data ML leakage/IID caution. |
| Zou and Hastie (2005) | ElasticNet method. |
| Chen and Guestrin (2016) | XGBoost method. |
| Ke et al. (2017) | LightGBM method. |
| Nori et al. (2019) / InterpretML | EBM implementation and interpretability. |
| Lundberg and Lee (2017) | SHAP prediction-level explanation. |

### Data Sources

| Source | Use |
| --- | --- |
| ECB Statistical Data Warehouse | Policy rates, lending rates, Euribor, sovereign yields, HHI, loans. |
| Eurostat | Unemployment and GDP. |
| World Bank GFDD | NPL and capital ratio. |

---

## 7. Source Quality Rules

1. Use peer-reviewed articles, central bank working papers, official documentation, and official data sources.
2. Do not cite a paper unless the writing agent has verified the title, authors, year, and key claim.
3. Do not use vague phrases such as "the literature shows" without naming the exact paper and claim.
4. Do not cite old theses as evidence. Old theses are only writing/structure references, not academic sources.
5. Do not cite a source for a claim it does not support.
6. Use recent sources for recent claims, especially the 2022-2025 tightening cycle.

---

## 8. Active Research Protocol

The writing agent must think like a researcher, not only like an editor. During the full thesis-writing process, it should actively search for and verify relevant sources whenever a claim needs support.

### When to Search

The writing agent must search or verify sources when:

1. A paragraph makes a factual claim about monetary policy, pass-through, bank behavior, machine learning, XAI, or panel evaluation.
2. The draft uses a source from memory and the exact claim has not been verified.
3. A cited paper is old and a recent source may exist, especially for the 2022-2025 tightening cycle.
4. The thesis makes a gap claim such as "few studies" or "no study combines."
5. The writing depends on source-specific details such as sample period, method, finding, or data source.

### Source Hierarchy

Use sources in this order:

1. Peer-reviewed journal articles.
2. ECB, Bundesbank, BIS, IMF, World Bank, or official statistical documentation.
3. Working papers from central banks, NBER, CEPR, arXiv, SSRN, or university repositories.
4. Software/documentation sources only for method implementation details, not economic claims.
5. Past student theses only for structure and writing lessons, never as evidence.

### Citation Ledger

For every section draft, the writing agent must maintain a citation ledger:

| Paragraph | Claim | Source | Why the source supports it | Confidence |
| --- | --- | --- | --- | --- |

The ledger must make clear whether the paragraph rests on:

- a verified academic source,
- an official data source,
- an empirical fact from this thesis project,
- a modeling result,
- or the author's own synthesis.

### Verification Rules

1. Never invent citations.
2. Never cite a paper without checking that it exists.
3. Never cite a paper for a stronger claim than it actually supports.
4. Prefer direct source links, DOI pages, official publisher pages, or central bank PDFs.
5. If a source is uncertain, mark it as uncertain and ask Vedarth before using it.
6. Keep the BibTeX file aligned with the final citations.
7. At the end of each writing session, report new sources added, sources rejected, and claims still needing support.

---

## 9. Proposed Chapter Structure

Required structure:

1. Introduction
2. Literature Review and Research Gap
3. Data and Preprocessing
4. Methodology and Model Design
5. Empirical Results
6. Robustness and Interpretation Checks
7. Conclusion

Data and Preprocessing must remain the third chapter, followed by Methodology.

---

## 10. Writing Workflow

For each section, use this sequence:

1. **Source check:** list the exact papers/data reports used and the claims they support.
2. **Paragraph outline:** one bullet per paragraph, with the citation or empirical result attached.
3. **Draft:** write in LaTeX-compatible prose.
4. **Claim ledger:** after drafting, produce a table mapping each paragraph to sources/results.
5. **User annotation:** Vedarth marks unclear, uncomfortable, or untrue sentences.
6. **Revision:** produce a cleaner version that preserves Vedarth's voice.

No final section should be accepted without a claim ledger.

---

## 11. Style Rules

Follow the style of the current introduction, but make it more accurate and
academically controlled. The bundled UvA guidance permits `I`, `we`, and passive
constructions when used naturally. Use one controlled voice consistently within
a section.

Practical style:

- Short sentences for main claims.
- Longer sentences only when explaining mechanisms.
- Avoid filler transitions.
- Avoid exaggerated language.
- Avoid "proves", "guarantees", "fundamentally broken", "drivers" unless technically justified.
- Prefer "predicts", "is associated with", "is used by the model", "corresponds to".
- Use exact numbers from final outputs when discussing results.
- Do not place final result numbers in the introduction.
- The introduction should motivate and preview, not teach every technical detail.

---

## 12. Next Dedicated Writing Chat Prompt

Use this prompt in a new chat:

```text
I need help rewriting the first three thesis sections at UvA MSc level. Your role is a thesis-writing tutor and research editor, not a ghostwriter. I must remain the principal author and be able to defend every sentence.

First read:
- docs/management/thesis_writing_execution_plan.md
- docs/management/thesis_master_context.md
- docs/management/methodology_execution_plan.md
- outputs/reports/extension_suite_audit.md
- overleaf_thesis/01_introduction.tex
- overleaf_thesis/02_literature_review.tex
- overleaf_thesis/03_data_and_preprocessing.tex
- overleaf_thesis/BibTeXTemplate.bib
- docs/management/thesis_requirements.md
- docs/management/writing_style.md

Also inspect docs/references/thesis_guidelines/ and docs/references/prior_theses/THESIS_ANALYSIS_REPORT.md for UvA rules and writing lessons.

You must actively search for and verify relevant academic/official sources throughout the writing process. Do not rely only on the existing BibTeX file or memory. Whenever a paragraph makes a factual or literature claim, verify that the citation actually supports that claim. Keep a citation ledger for each section and report new sources added, sources rejected, and claims that still need support.

Do not start by rewriting. First produce:
1. A diagnosis of the current introduction, literature review, and data chapter.
2. A source/citation map showing which claims need which papers.
3. A paragraph-level outline for the revised first three sections.

After I approve the outline, draft one section at a time in LaTeX-compatible text. For every drafted section, also provide a claim ledger mapping each paragraph to its source, dataset fact, or modeling result. Avoid causal overclaiming. Preserve the current introduction's broad style, but make it more precise and defensible.

Important writing constraints:
- Use a controlled academic voice consistently.
- Keep the introduction to about two pages.
- Do not explicitly state "this is not causal" in the introduction. Frame the study as predictive benchmarking instead.
- Do not reveal final model winners in the introduction. Results belong in the results chapter.
- Keep Data and Preprocessing as Chapter 3, followed by Methodology.
```

---

## 13. Immediate Fix List Before Drafting

1. Keep Data and Preprocessing as Chapter 3 and Methodology as Chapter 4.
2. Verify all BibTeX entries against sources.
3. Add any missing citations needed for pass-through timing, panel ML, and XAI.
4. Remove old claims about tree-based models being the main test.
5. Remove unsupported robustness claims such as panel Granger causality unless implemented.
6. Incorporate the joint-output ElasticNet extension without presenting it as a causal decomposition.
7. Fix encoding artifacts in Overleaf files.
8. Align the research question with the final methodology:

```text
Can nonlinear machine learning models improve pseudo-out-of-sample prediction of euro-area bank lending-rate adjustments following ECB policy-rate changes, compared with linear and econometric baselines, and what observable features shape the predictive behavior of these models?
```

This question is safer and more accurate than asking whether ML "outperforms" in a way that implies it must win.
