# Claim Ledger — Chapter 1, Introduction

**Drafted:** 2026-06-13. Maps every paragraph of `overleaf_thesis/01_introduction.tex`
to its basis. Sign-off column is for Vedarth to mark each claim as owned and
defensible, or to flag for change.

Citation verification: the six academic sources below were checked against their
publisher or repository records on 2026-06-13. Title, authors, year, venue, and
pages match the BibTeX entries, and each supports the specific claim attached.

| # | Paragraph claim | Basis | Why it holds | Confidence | Sign-off |
|---|---|---|---|---|---|
| P1 | ECB sets one stance, but borrowers face bank rates; pass-through is the policy-to-lending-rate link the ECB monitors. | cite: ecb_transmission, ecb_mir_methodology | ECB transmission page describes lending/deposit rates as indirect outcomes; MIR methodology defines the bank-rate statistics. Framing claim, no number. | High | |
| P2 | Pass-through is incomplete in the short run and stronger over longer horizons; speed and extent vary across countries. This makes it a prediction problem. | cite: deBondt2002, kok2006; author | de Bondt (2002, ECB WP 136) finds incomplete short-run, stronger long-run pass-through; Kok Sorensen and Werner (2006, ECB WP 580) document cross-country heterogeneity. The "prediction problem" framing is the author's synthesis. | High | |
| P3 | Balance-sheet conditions (capital, NPLs, sovereign exposure), funding costs, and market competition drive heterogeneous pass-through; this motivates the predictor families. | cite: altavilla2020, illes2019, vanleuvensteijn2013; author | Altavilla, Canova and Ciccarelli (2020, JME 110, 81-98) link heterogeneous lending rates to bank characteristics; Illes, Lombardi and Mizen (2019, JIMF 93, 117-141) show lending rates diverged from policy rates via funding costs; van Leuvensteijn et al. (2013, Applied Economics 45(11), 1359-1380) link competition to stronger pass-through. Predictor mapping is author synthesis. | High | |
| P4 | Sample 2003-2025 spans low/negative rates and the 2022 tightening; ECB raised key rates to multi-decade highs and lending rates rose; this is a demanding generalisation test. | cite: ecb_policy_rates, ecb_eb202306; author, data | Key ECB interest-rates data shows the rate path; Economic Bulletin 6/2023 documents tightening transmission to lending rates. Sample bounds are a dataset fact. "Demanding test" is author framing. No specific rate numbers stated, so no risk of a number error here. | High | |
| P5 | The study frames pass-through as supervised prediction plus interpretation; targets, 19-country monthly panel, model comparison, ECM benchmark, regularised and flexible models; interpretation reads behaviour, not causation. | cite: deBondt2002, kok2006; author, data | ECM-as-benchmark grounded in the pass-through literature; targets, panel scope, and model strategy are this project's design and data. The single causal-boundary statement lives here, stated plainly and once. | High | |
| P6 | Central research question (verbatim, locked wording). | author | Matches the locked question in thesis_master_context.md and the meeting decks. | High | |
| P7 | Three subquestions: predictive performance, interpretation, joint-output. | author | SQ1 and SQ2 from the locked design; SQ3 added per meeting 4 joint-output work. Note: master context still lists two subquestions and must be updated to agree (fix item 4). | High | |
| P8 | Chapter roadmap. | author | Maps to the final 7-chapter structure and the \label keys in main.tex. | High | |

## Notes for sign-off

- No empirical result numbers appear in the introduction, by design.
- The causal boundary is stated exactly once (P5), without a defensive disclaimer.
- One dependency to close: subquestion count in `thesis_master_context.md` (two)
  versus this introduction (three). Tracked as fix item 4 in the skeleton.
- Sources verified 2026-06-13: Altavilla et al. (2020) JME 110:81-98; Illes et al.
  (2019) JIMF 93:117-141; van Leuvensteijn et al. (2013) Applied Economics
  45(11):1359-1380; de Bondt (2002) ECB WP 136; Kok Sorensen and Werner (2006)
  ECB WP 580; ECB transmission, MIR, key-rates, and Economic Bulletin 6/2023 pages.
