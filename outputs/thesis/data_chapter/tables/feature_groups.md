# Feature groups planned for the modeling pipeline.

| feature_group                      | variables                                                                      | construction_or_timing                                                     | modeling_role           |
| ---------------------------------- | ------------------------------------------------------------------------------ | -------------------------------------------------------------------------- | ----------------------- |
| Policy dynamics                    | dpolicy_rate, dpolicy_rate_lag1, dpolicy_rate_lag2, dpolicy_rate_lag3          | Current and delayed policy-rate changes.                                   | Predictor block         |
| Rate levels and inertia            | policy_rate_lag1, target-specific lending-rate lag, target-specific change lag | Prior levels and recent target movement.                                   | Predictor block         |
| Market funding conditions          | euribor_3m_lag1, euribor_vol_lag1                                              | Lagged money-market level and short-run volatility.                        | Predictor block         |
| Macroeconomic controls             | hicp_yoy_lag1, unemployment_lag1, gdp_growth                                   | Lagged inflation and unemployment plus publication-lag-aligned GDP growth. | Predictor block         |
| Credit depth and banking structure | log_loan_to_gdp_lag1, hhi, hhi_imputed                                         | Credit-depth proxy, annual banking concentration, and its quality flag.    | Predictor block         |
| Bank balance-sheet conditions      | npl_ratio, npl_stale, capital_ratio, capital_stale                             | Annual balance-sheet variables and staleness indicators.                   | Predictor block         |
| Sovereign risk                     | sovereign_spread_lag1                                                          | Lagged spread relative to Germany.                                         | Predictor block         |
| Regime and country controls        | is_zlb_era, country indicators or fixed effects                                | Known calendar regime and country heterogeneity controls.                  | Predictor/control block |
| Evaluation flag                    | is_action_window                                                               | Used for sample reporting and scoring, not as a main predictive shortcut.  | Evaluation only         |
