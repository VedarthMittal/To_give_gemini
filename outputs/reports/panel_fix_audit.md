# Panel Fix Audit

Generated after repairing the ECB policy-change calculation in `src/data/preprocess.py`.

## Summary

| metric | before | after |
| --- | --- | --- |
| rows | 5244 | 5244 |
| columns | 21 | 23 |
| countries | 19 | 19 |
| months | 276 | 276 |
| duplicate_country_date_rows | 0 | 0 |
| unique_action_months | 115 | 112 |
| action_window_rows | 2185 | 2128 |
| policy_change_months | 46 | 46 |
| rows_with_changed_dpolicy_rate | 19 | 0 |
| rows_with_changed_action_window | 57 | 0 |
| npl_stale_rows | not present | 324 |
| capital_stale_rows | not present | 324 |
| dlending_rate_nfc_nonmissing | 4745 | 4745 |
| dpolicy_rate_nonmissing | 5243 | 5244 |
| npl_ratio_nonmissing | 3864 | 3864 |
| capital_ratio_nonmissing | 3936 | 3936 |

## Columns Added

- `npl_stale`: true when `npl_ratio` was carried forward because the lagged World Bank year was unavailable.
- `capital_stale`: true when `capital_ratio` was carried forward because the lagged World Bank year was unavailable.

## First 12 Monthly Policy Flags After Fix

```text
   date  policy_rate  dpolicy_rate  is_action_window  is_zlb_era
2003-01         2.75          0.00                 0           0
2003-02         2.75          0.00                 0           0
2003-03         2.75          0.00                 0           0
2003-04         2.50         -0.25                 1           0
2003-05         2.50          0.00                 1           0
2003-06         2.50          0.00                 1           0
2003-07         2.00         -0.50                 1           0
2003-08         2.00          0.00                 1           0
2003-09         2.00          0.00                 1           0
2003-10         2.00          0.00                 1           0
2003-11         2.00          0.00                 0           0
2003-12         2.00          0.00                 0           0
```

## 2022 Tightening Timing After Fix

```text
   date  policy_rate  dpolicy_rate  is_action_window  is_zlb_era
2022-05         0.00          0.00                 0           1
2022-06         0.00          0.00                 0           1
2022-07         0.00          0.00                 0           0
2022-08         0.50          0.50                 1           0
2022-09         0.50          0.00                 1           0
2022-10         1.25          0.75                 1           0
2022-11         1.25          0.00                 1           0
2022-12         2.00          0.75                 1           0
2023-01         2.50          0.50                 1           0
```

## OLS Pass-Through Stability

Maximum absolute change in country-level move-month OLS coefficients: `0.000000000000`.
The coefficients did not move materially because the false January 2003 policy changes had missing first-differenced lending-rate targets.

## Audit Tables

- `outputs/tables/panel_fix_summary.csv`
- `outputs/tables/panel_fix_policy_month_audit.csv`
- `outputs/tables/panel_fix_changed_dpolicy_rows.csv`
- `outputs/tables/panel_fix_changed_action_rows.csv`
- `outputs/tables/panel_fix_ols_coefficients.csv`
- `outputs/tables/panel_fix_stale_flags_by_country.csv`
