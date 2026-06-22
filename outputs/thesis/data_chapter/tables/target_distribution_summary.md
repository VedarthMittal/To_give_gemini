# Descriptive distribution diagnostics for policy-rate and lending-rate changes.

| variable          | analysis_unit      | n     | missing_rows | mean    | std    | min   | p1      | p5    | p25   | p50   | p75  | p95  | p99    | max  | skewness | kurtosis |
| ----------------- | ------------------ | ----- | ------------ | ------- | ------ | ----- | ------- | ----- | ----- | ----- | ---- | ---- | ------ | ---- | -------- | -------- |
| dpolicy_rate      | unique months      | 276   | 0            | -0.0022 | 0.1501 | -0.75 | -0.5    | -0.25 | 0     | 0     | 0    | 0.25 | 0.5    | 0.75 | 0.1291   | 9.8589   |
| dlending_rate_nfc | country-month rows | 4,745 | 499          | -0.0029 | 0.2476 | -1.96 | -0.7156 | -0.41 | -0.11 | 0     | 0.11 | 0.38 | 0.7356 | 1.25 | -0.2165  | 4.2612   |
| dlending_rate_hh  | country-month rows | 4,745 | 499          | -0.0052 | 0.1179 | -0.9  | -0.3656 | -0.18 | -0.05 | -0.01 | 0.05 | 0.18 | 0.3156 | 0.69 | -0.5949  | 7.3572   |
