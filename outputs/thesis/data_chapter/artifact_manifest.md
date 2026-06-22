# Data Chapter Artifact Manifest

Generated from `data/processed/panel.csv` for Chapter 3 candidate tables and figures.

Interpretation note: distribution and correlation outputs are descriptive diagnostics. They should not be worded as normality evidence, causal evidence, or proof of transmission mechanisms.

## Tables

### panel_scope
- Files: tables/panel_scope.csv, tables/panel_scope.md, tables/panel_scope.tex
- Shows: Final panel scope and key audit counts.
- Likely use: main-text candidate
- Notes: Compact scope table for the opening data section.

### data_sources_and_variables
- Files: tables/data_sources_and_variables.csv, tables/data_sources_and_variables.md, tables/data_sources_and_variables.tex
- Shows: Main data sources, variables, and panel treatment.
- Likely use: main-text candidate
- Notes: Useful as a concise source table; longer variable details are in the dictionary table.

### feature_groups
- Files: tables/feature_groups.csv, tables/feature_groups.md, tables/feature_groups.tex
- Shows: Feature groups planned for the modeling pipeline.
- Likely use: main-text candidate
- Notes: Designed to align with the explicit feature allowlist in the methodology plan.

### variable_dictionary
- Files: tables/variable_dictionary.csv, tables/variable_dictionary.md, tables/variable_dictionary.tex
- Shows: Variable dictionary for the final panel.
- Likely use: appendix candidate
- Notes: Too detailed for most main-text layouts, but useful as an audit table.

### missingness_with_reason
- Files: tables/missingness_with_reason.csv, tables/missingness_with_reason.md, tables/missingness_with_reason.tex
- Shows: Missingness counts and likely data reasons in the final panel.
- Likely use: main-text or appendix candidate
- Notes: Main text can use a shortened version; full version is appendix-ready.

### country_coverage
- Files: tables/country_coverage.csv, tables/country_coverage.md, tables/country_coverage.tex
- Shows: Country-level panel and lending-rate coverage.
- Likely use: main-text or appendix candidate
- Notes: Useful for explaining late euro area entrants and the balanced country-date spine.

### evaluation_sample
- Files: tables/evaluation_sample.csv, tables/evaluation_sample.md, tables/evaluation_sample.tex
- Shows: Observed target rows in the 2013-2025 expanding-window evaluation period.
- Likely use: main-text candidate
- Notes: Reports the sample available for final out-of-sample scoring by target.

### target_distribution_summary
- Files: tables/target_distribution_summary.csv, tables/target_distribution_summary.md, tables/target_distribution_summary.tex
- Shows: Descriptive distribution diagnostics for policy-rate and lending-rate changes.
- Likely use: main-text or appendix candidate
- Notes: dpolicy_rate is summarized over unique months because it is common across countries; skewness and kurtosis are descriptive diagnostics only.

### missingness_by_country
- Files: tables/missingness_by_country.csv, tables/missingness_by_country.md, tables/missingness_by_country.tex
- Shows: Country-level missingness for target and candidate predictor variables.
- Likely use: appendix candidate
- Notes: Wide audit table; useful for appendix or data-quality checks.

### stale_flags_by_country
- Files: tables/stale_flags_by_country.csv, tables/stale_flags_by_country.md, tables/stale_flags_by_country.tex
- Shows: Country-level counts of NPL and capital-ratio staleness flags.
- Likely use: appendix candidate
- Notes: Pairs naturally with the stale-flags heatmap.

### feature_correlation_matrix
- Files: tables/feature_correlation_matrix.csv, tables/feature_correlation_matrix.md, tables/feature_correlation_matrix.tex
- Shows: Pairwise Pearson correlation matrix for candidate predictors and targets.
- Likely use: appendix candidate
- Notes: Supports the correlation heatmap; pairwise complete observations are used.

### verification_checks
- Files: tables/verification_checks.csv, tables/verification_checks.md, tables/verification_checks.tex
- Shows: Automated verification checks for the data chapter artifacts.
- Likely use: appendix candidate
- Notes: Confirms panel dimensions, duplicate status, policy commonality, action-window logic, and missingness reconciliation.

### figure_readability_check
- Files: tables/figure_readability_check.csv, tables/figure_readability_check.md, tables/figure_readability_check.tex
- Shows: Image-size and export checks for generated thesis figures.
- Likely use: appendix candidate
- Notes: Automated check that thesis-size PNG/PDF exports exist at readable dimensions.

## Figures

### policy_rate_action_windows
- Files: figures/policy_rate_action_windows.png, figures/policy_rate_action_windows.pdf
- Caption: ECB policy-rate level with shaded policy action-window months and markers for policy-change months.
- Likely use: main-text candidate
- Notes: Useful for explaining the timing convention and action-window evaluation sample.

### target_distributions
- Files: figures/target_distributions.png, figures/target_distributions.pdf
- Caption: Histograms for dpolicy_rate, dlending_rate_nfc, and dlending_rate_hh with a zero reference line; dpolicy_rate is shown over unique months.
- Likely use: main-text or appendix candidate
- Notes: Descriptive distribution diagnostics only; no normality claim is made.

### lending_rate_dispersion_over_time
- Files: figures/lending_rate_dispersion_over_time.png, figures/lending_rate_dispersion_over_time.pdf
- Caption: Median and middle 50 percent of country lending rates, alongside the ECB policy rate.
- Likely use: main-text candidate
- Notes: Shows time variation in retail-rate levels and cross-country dispersion without causal wording.

### selected_country_lending_rates_vs_policy
- Files: figures/selected_country_lending_rates_vs_policy.png, figures/selected_country_lending_rates_vs_policy.pdf
- Caption: Small multiples for Germany, France, Italy, Spain, Greece, and Ireland, showing NFC and household lending rates with the ECB policy rate.
- Likely use: main-text or appendix candidate
- Notes: Good for visualizing selected country paths; may be better in an appendix if the main text is crowded.

### country_coverage_heatmap
- Files: figures/country_coverage_heatmap.png, figures/country_coverage_heatmap.pdf
- Caption: Monthly availability of the NFC and house-purchase lending-rate series. The two series have identical coverage.
- Likely use: main-text or appendix candidate
- Notes: Shows precisely where lending-rate observations are absent without duplicating identical panels.

### missingness_bar_chart
- Files: figures/missingness_bar_chart.png, figures/missingness_bar_chart.pdf
- Caption: Horizontal bar chart of missing target and predictor information, annotated with percentages and row counts.
- Likely use: main-text candidate
- Notes: Compact visual companion to the missingness table.

### annual_stale_flags_heatmap
- Files: figures/annual_stale_flags_heatmap.png, figures/annual_stale_flags_heatmap.pdf
- Caption: Country-year heatmaps showing the share of months flagged stale for NPL and capital-ratio variables.
- Likely use: appendix candidate
- Notes: Best used to document World Bank annual-data limitations near the end of the sample.

### sovereign_spread_over_time
- Files: figures/sovereign_spread_over_time.png, figures/sovereign_spread_over_time.pdf
- Caption: Monthly sovereign yield spreads relative to Germany for selected countries.
- Likely use: main-text or appendix candidate
- Notes: Useful as a descriptive risk-condition figure; it does not make causal claims.

### feature_correlation_heatmap
- Files: figures/feature_correlation_heatmap.png, figures/feature_correlation_heatmap.pdf
- Caption: Pairwise Pearson correlations among candidate predictors and lending-rate-change targets.
- Likely use: appendix candidate
- Notes: Good as a diagnostic; pairwise correlations do not imply causal structure.

### loan_to_gdp_distribution
- Files: figures/loan_to_gdp_distribution.png, figures/loan_to_gdp_distribution.pdf
- Caption: Distribution of reconstructed raw loan-to-GDP proxy and the stored log(1 + raw) transformation.
- Likely use: appendix candidate
- Notes: Raw proxy is reconstructed as expm1(log_loan_to_gdp), matching preprocessing.
