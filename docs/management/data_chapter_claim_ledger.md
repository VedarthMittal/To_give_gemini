# Data and Preprocessing Claim Ledger

**Chapter file:** `overleaf_thesis/03_data_and_preprocessing.tex`  
**Last verified:** 2026-06-10

## Chapter Opening

| Paragraph | Claim type | Support |
| --- | --- | --- |
| P1 | Dataset fact; thesis argument | `data/processed/panel.csv`; `src/data/preprocess.py`; chapter structure |

## 3.1 Dataset Coverage and Sources

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 | Dataset fact; explanatory definition | `panel.csv`: 19 countries, 276 months, 5,244 rows; `preprocess.py` fixed country-date construction |
| P2 | Source citation; dataset fact | ECB MIR raw metadata in `data/raw/mir_nfc_lending_rates.csv` and `mir_household_lending_rates.csv`; `ecb_mir_methodology`; `ecb_sdw`; `ecb_policy_rates`; `eurostat_database`; `worldbank_gfdd` |
| P3 and Table 3.1 | Dataset fact; thesis argument | Raw-file inventory; `preprocess.py`; official source documentation |
| P4 | Dataset fact | `outputs/thesis/data_chapter/tables/country_coverage.csv`; raw ECB MIR files |
| P5 and Figure 3.1 | Dataset fact | `country_coverage_heatmap.pdf`; verified identical NFC and house-purchase availability masks |

## 3.2 Prediction Outcomes and Policy Timing

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 and Equation 3.1 | Dataset fact; modeling design fact | `preprocess.py`, line constructing `dlending_rate_nfc`; `thesis_master_context.md` |
| P2 and Equation 3.2 | Dataset fact; modeling design fact | `preprocess.py`, line constructing `dlending_rate_hh`; ECB raw metadata identifies house-purchase coverage |
| P3 | Dataset fact; thesis design fact | Netherlands values in `panel.csv`; worked example in `supervisor_feedback_2026_05_21.md`; NFC-primary design in `methodology_execution_plan.md` |
| P4 | Source citation; dataset construction fact | `ecb_policy_rates`; `preprocess.py` start-of-month conversion |
| P5 | Modeling design fact; dataset count | `preprocess.py` four-month rolling action flag; `verification_checks.csv`: 46 change months and 2,128 action-window rows |
| P6 and Figure 3.2 | Modeling design fact | `policy_rate_action_windows.pdf`; model allowlists and `methodology_claim_ledger.md` confirm the action flag is not a predictor |

## 3.3 Lending-Rate Patterns in the Sample

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 and Figure 3.3 | Dataset fact; statistical definition | Figure generator computes monthly cross-country median, 25th percentile, and 75th percentile |
| P2 | Dataset fact; thesis argument | `lending_rate_dispersion_over_time.pdf`; `panel.csv` |
| P3 and Table 3.2 | Dataset fact; modeling-design clarification | `target_distribution_summary.csv`; 4,745 observed values for each outcome; descriptive use only |

## 3.4 Temporal Alignment of Source Data

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 | Dataset construction fact; thesis argument | Raw source frequencies; `preprocess.py` |
| P2 and Table 3.3 | Dataset construction fact; modeling design fact | `preprocess.py`; Chapter 4 predictor construction |
| P3 | Dataset construction fact | HICP, sovereign spread, Euribor volatility, and loan-to-GDP transformations in `preprocess.py` |
| P4 | Source citation; dataset construction fact | Exact month-to-quarter map in `preprocess.py`; Eurostat T+30 publication timing in `eurostat_gdp_timing` |
| P5 | Dataset construction fact | Previous-year merge, forward fill, and stale/imputation flags in `preprocess.py`; 324 NPL and 324 capital stale rows in `verification_checks.csv` |

## 3.5 Missing Data and Data Quality

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 | Dataset fact; transformation fact | Missingness logic in `preprocess.py`; `missingness_with_reason.csv` |
| P2 and Figure 3.4 | Dataset fact | `missingness_bar_chart.pdf`; 480 missing rate levels plus 19 first-difference losses equals 499 missing targets |
| P3 | Thesis argument; dataset handling fact | Literature motivation is established in Chapter 2; no outcome imputation in `preprocess.py` |
| P4 | Modeling design fact | Fold-specific handling in `src/models/run_modeling_pipeline.py`; methodology Chapter 4 |

## 3.6 Evaluation Sample

| Paragraph or item | Claim type | Support |
| --- | --- | --- |
| P1 | Modeling design fact; dataset fact | Evaluation years 2013--2025; `evaluation_sample.csv`; 2,964 possible and 2,926 observed rows |
| P2 and Table 3.4 | Modeling design fact; dataset fact | `evaluation_sample.csv`: 986 action-window and 1,940 non-action observations |
| P3 | Thesis argument; modeling design fact | Chapter 4 workflow and preprocessing design |

## Source Verification Record

### Verified and used

- ECB Data Portal, bank interest-rate methodology: monthly MFI interest-rate coverage, borrower sectors, new business, and annualised percentage units.
- ECB Data Portal, key ECB interest rates: the Governing Council sets common euro-area rates and the MRO definition.
- Eurostat database: source relevance for HICP, unemployment, and GDP data.
- Eurostat GDP metadata: preliminary GDP flash estimates are published approximately 30 days after quarter-end.
- World Bank Global Financial Development DataBank and indicator pages: non-performing loans and bank capital-to-assets ratios.

### Bibliography changes

- Updated `ecb_sdw` from the retired Statistical Data Warehouse name to `ECB Data Portal`.
- Updated the ECB policy-rate entry to the current Key ECB Interest Rates page.
- Replaced the old World Bank landing-page URL with the active Global Financial Development DataBank URL.
- Added `eurostat_gdp_timing` for the T+30 GDP release claim.

### Rejected or not used

- The generic ECB homepage was not used to define the two lending-rate outcomes because the MIR methodology and raw-series metadata are more precise.
- Separate World Bank citations for each indicator were not added because the verified Global Financial Development database entry supports the source statement without creating unnecessary same-author citations.
- The distribution histogram was not included in the main chapter because the compact target-scale table communicates the relevant point without duplicating evidence.

## Claims Requiring Author Confirmation

1. The dataset contains 19 countries and excludes Croatia. The raw files also exclude Croatia because the download scripts explicitly request the same 19-country list and omit `HR`/`HRV`. This is therefore a prior sample-selection decision, not a lack of Croatian source data. Direct checks of the official ECB API confirm that both Croatian MIR lending-rate series are available from January 2023. The chapter describes the verified 19-country study sample without claiming that it contains every euro-area member as of 2025.
2. The GDP alignment is an explicit conservative approximation, not a historical real-time-vintage reconstruction. The wording must remain qualified in this way.
3. No modeling result is reported in Chapter 3. All numerical statements concern data construction, descriptive variation, or sample size.
