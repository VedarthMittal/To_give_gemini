# Data Chapter Validation Report

**Validated:** 2026-06-10  
**Chapter:** `overleaf_thesis/03_data_and_preprocessing.tex`

## Content Checks

- Every user annotation was read before revision.
- Annotation text and drafting comments have been removed.
- The household outcome is described precisely as the cost of borrowing for house purchase.
- Percentage-point changes are explained with the verified Netherlands January 2023 example.
- The action window is explained with a concrete four-month example.
- The heterogeneity figure is retained and its median and middle-50-percent display are explained in plain language.
- Distribution evidence is presented once, through a compact target-scale table. No normality assumption is claimed.
- Source frequency and publication timing are separated from model-specific lag construction.
- Missingness reasons are explained with concrete data requirements rather than internal variable names.
- No final model performance result is reported in the data chapter.

## Numerical Checks

| Check | Verified value |
| --- | ---: |
| Rows | 5,244 |
| Columns | 23 |
| Countries | 19 |
| Months | 276 |
| Duplicate country-month records | 0 |
| Observed NFC target values | 4,745 |
| Observed house-purchase target values | 4,745 |
| Policy-change months | 46 |
| Full-sample action-window observations | 2,128 |
| Possible evaluation observations, 2013--2025 | 2,964 |
| Observed evaluation values per target | 2,926 |
| Observed action-window evaluation values | 986 |
| Observed non-action evaluation values | 1,940 |

NFC and house-purchase lending-rate availability masks match exactly. Their target-availability masks also match exactly.

## Source Checks

- ECB MIR methodology verified against the official ECB Data Portal.
- ECB key interest-rate definition verified against the official ECB Data Portal.
- Eurostat database relevance verified.
- Eurostat T+30 GDP publication timing verified against official national-accounts metadata.
- World Bank Global Financial Development DataBank and indicator definitions verified.
- Bibliography titles, URLs, access dates, and relevance were updated only after verification.

## LaTeX and Visual Checks

- Full thesis compiled successfully with Tectonic.
- No overfull boxes, underfull boxes, undefined citations, or undefined references remain in the compilation log.
- Chapter 3 renders across nine pages.
- All four main-text figures were inspected at rendered thesis size.
- Source, target-scale, timing, and evaluation tables fit within the page margins.
- No em dashes are present in the chapter.

## Remaining Author Decision

The code fixes the study sample at 19 countries. Croatia is absent because the ECB, Eurostat, and World Bank download scripts explicitly omit `HR`/`HRV`; it was not removed because the source data were unavailable. Direct official ECB API checks found 36 monthly observations for both Croatian MIR lending-rate series from January 2023 through December 2025. Adding Croatia would require rebuilding the dataset, regenerating Chapter 3 artifacts, rerunning every model and audit, and revising all sample counts and results. The chapter therefore reports the current verified sample without presenting it as the complete 2025 euro-area membership.
