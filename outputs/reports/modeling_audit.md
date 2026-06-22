# Modeling Pipeline Audit

Generated: 2026-05-18T21:30:50

## Data

- Source: `data\processed\panel.csv`
- Rows: 5,244
- Countries: 19
- Period: 2003-01-01 to 2025-12-01
- Old exploratory RMSE outputs were not read or reused.

## Leakage Checks

- All outer folds have train_end earlier than test_start: True
- Hyperparameter tuning used validation years Y-3, Y-2, and Y-1.
- No global feature-missingness drop was performed.
- Linear imputers and scalers are fit inside each train split.
- ECM long-run residuals are estimated separately inside each fold.
- `is_action_window` is used for scoring, not as a model feature.

## Model Suite

1. ZeroChange
2. PolicyLagFE_OLS
3. ECM_policy
4. ECM_euribor
5. ElasticNet
6. EBM
7. XGBoost
8. LightGBM

## Outer Fold Counts

| target | test_year | train_start | train_end | test_start | test_end | train_rows_with_target | test_rows_with_target | test_action_rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfc | 2013 | 2003-01-01 | 2012-12-01 | 2013-01-01 | 2013-12-01 | 1819 | 204 | 85 |
| nfc | 2014 | 2003-01-01 | 2013-12-01 | 2014-01-01 | 2014-12-01 | 2023 | 215 | 161 |
| nfc | 2015 | 2003-01-01 | 2014-12-01 | 2015-01-01 | 2015-12-01 | 2238 | 227 | 18 |
| nfc | 2016 | 2003-01-01 | 2015-12-01 | 2016-01-01 | 2016-12-01 | 2465 | 228 | 76 |
| nfc | 2017 | 2003-01-01 | 2016-12-01 | 2017-01-01 | 2017-12-01 | 2693 | 228 | 0 |
| nfc | 2018 | 2003-01-01 | 2017-12-01 | 2018-01-01 | 2018-12-01 | 2921 | 228 | 0 |
| nfc | 2019 | 2003-01-01 | 2018-12-01 | 2019-01-01 | 2019-12-01 | 3149 | 228 | 0 |
| nfc | 2020 | 2003-01-01 | 2019-12-01 | 2020-01-01 | 2020-12-01 | 3377 | 228 | 0 |
| nfc | 2021 | 2003-01-01 | 2020-12-01 | 2021-01-01 | 2021-12-01 | 3605 | 228 | 0 |
| nfc | 2022 | 2003-01-01 | 2021-12-01 | 2022-01-01 | 2022-12-01 | 3833 | 228 | 95 |
| nfc | 2023 | 2003-01-01 | 2022-12-01 | 2023-01-01 | 2023-12-01 | 4061 | 228 | 228 |
| nfc | 2024 | 2003-01-01 | 2023-12-01 | 2024-01-01 | 2024-12-01 | 4289 | 228 | 133 |
| nfc | 2025 | 2003-01-01 | 2024-12-01 | 2025-01-01 | 2025-12-01 | 4517 | 228 | 190 |
| hh | 2013 | 2003-01-01 | 2012-12-01 | 2013-01-01 | 2013-12-01 | 1819 | 204 | 85 |
| hh | 2014 | 2003-01-01 | 2013-12-01 | 2014-01-01 | 2014-12-01 | 2023 | 215 | 161 |
| hh | 2015 | 2003-01-01 | 2014-12-01 | 2015-01-01 | 2015-12-01 | 2238 | 227 | 18 |
| hh | 2016 | 2003-01-01 | 2015-12-01 | 2016-01-01 | 2016-12-01 | 2465 | 228 | 76 |
| hh | 2017 | 2003-01-01 | 2016-12-01 | 2017-01-01 | 2017-12-01 | 2693 | 228 | 0 |
| hh | 2018 | 2003-01-01 | 2017-12-01 | 2018-01-01 | 2018-12-01 | 2921 | 228 | 0 |
| hh | 2019 | 2003-01-01 | 2018-12-01 | 2019-01-01 | 2019-12-01 | 3149 | 228 | 0 |
| hh | 2020 | 2003-01-01 | 2019-12-01 | 2020-01-01 | 2020-12-01 | 3377 | 228 | 0 |
| hh | 2021 | 2003-01-01 | 2020-12-01 | 2021-01-01 | 2021-12-01 | 3605 | 228 | 0 |
| hh | 2022 | 2003-01-01 | 2021-12-01 | 2022-01-01 | 2022-12-01 | 3833 | 228 | 95 |
| hh | 2023 | 2003-01-01 | 2022-12-01 | 2023-01-01 | 2023-12-01 | 4061 | 228 | 228 |
| hh | 2024 | 2003-01-01 | 2023-12-01 | 2024-01-01 | 2024-12-01 | 4289 | 228 | 133 |
| hh | 2025 | 2003-01-01 | 2024-12-01 | 2025-01-01 | 2025-12-01 | 4517 | 228 | 190 |

## Prediction Row Count Check

| target | model | prediction_rows | same_count_within_target |
| --- | --- | --- | --- |
| nfc | EBM | 2926 | True |
| nfc | ECM_euribor | 2926 | True |
| nfc | ECM_policy | 2926 | True |
| nfc | ElasticNet | 2926 | True |
| nfc | LightGBM | 2926 | True |
| nfc | PolicyLagFE_OLS | 2926 | True |
| nfc | XGBoost | 2926 | True |
| nfc | ZeroChange | 2926 | True |
| hh | EBM | 2926 | True |
| hh | ECM_euribor | 2926 | True |
| hh | ECM_policy | 2926 | True |
| hh | ElasticNet | 2926 | True |
| hh | LightGBM | 2926 | True |
| hh | PolicyLagFE_OLS | 2926 | True |
| hh | XGBoost | 2926 | True |
| hh | ZeroChange | 2926 | True |

## Performance Summary

### NFC

| model | action_window_rmse | all_month_rmse | action_window_mae | all_month_mae | n_action_window | n_all_months |
| --- | --- | --- | --- | --- | --- | --- |
| ZeroChange | 0.31075221176956314 | 0.26727831283890635 | 0.2246653144016227 | 0.18169172932330824 | 986 | 2926 |
| PolicyLagFE_OLS | 0.2882997692926542 | 0.25914611671965576 | 0.20006532095506846 | 0.17368185888225668 | 986 | 2926 |
| ECM_policy | 0.28657535503512593 | 0.255760389637134 | 0.19936748255595432 | 0.17436149890375297 | 986 | 2926 |
| ECM_euribor | 0.27810544645047636 | 0.25153685269783554 | 0.1917527267697285 | 0.17036326159773704 | 986 | 2926 |
| ElasticNet | 0.26701824519687267 | 0.23800674311163905 | 0.1870885554185577 | 0.16061504770570809 | 986 | 2926 |
| EBM | 0.28059145051944295 | 0.245431169824872 | 0.20085018815973535 | 0.1698220297082807 | 986 | 2926 |
| XGBoost | 0.2882753910884312 | 0.24666473802841157 | 0.20035228644807976 | 0.16655549968651198 | 986 | 2926 |
| LightGBM | 0.2837290523403232 | 0.24466780082755324 | 0.19917155069617068 | 0.16636359597334768 | 986 | 2926 |

### Household

| model | action_window_rmse | all_month_rmse | action_window_mae | all_month_mae | n_action_window | n_all_months |
| --- | --- | --- | --- | --- | --- | --- |
| ZeroChange | 0.14387424078077146 | 0.10768536610168467 | 0.10113590263691681 | 0.07014695830485301 | 986 | 2926 |
| PolicyLagFE_OLS | 0.12260698878349179 | 0.09873248381164319 | 0.08755317043518121 | 0.06581454237925319 | 986 | 2926 |
| ECM_policy | 0.12633840531897747 | 0.10141987058460475 | 0.09041921768460533 | 0.06810162866959349 | 986 | 2926 |
| ECM_euribor | 0.12345979280652018 | 0.10013502207760779 | 0.08792661677010717 | 0.06739844939605426 | 986 | 2926 |
| ElasticNet | 0.13571598207213134 | 0.10448478234171878 | 0.09145074184205212 | 0.06738757850527899 | 986 | 2926 |
| EBM | 0.13757501889523305 | 0.10658260876087919 | 0.09937671047327735 | 0.07160251791382963 | 986 | 2926 |
| XGBoost | 0.1437861544933835 | 0.10739008748367088 | 0.09399117469052148 | 0.06726526819426562 | 986 | 2926 |
| LightGBM | 0.1461511528260222 | 0.10802389061600416 | 0.09614969981307307 | 0.06787029638629306 | 986 | 2926 |

## Inner Validation Fallbacks

Some validation years had fewer than 19 action-window observations, so all-month RMSE was used for that inner validation fold.

| target | model | outer_test_year | validation_year | action_obs | fallback_metric |
| --- | --- | --- | --- | --- | --- |
| hh | EBM | 2013 | 2010 | 0 | all_month_rmse |
| hh | EBM | 2016 | 2015 | 18 | all_month_rmse |
| hh | EBM | 2017 | 2015 | 18 | all_month_rmse |
| hh | EBM | 2018 | 2015 | 18 | all_month_rmse |
| hh | EBM | 2018 | 2017 | 0 | all_month_rmse |
| hh | EBM | 2019 | 2017 | 0 | all_month_rmse |
| hh | EBM | 2019 | 2018 | 0 | all_month_rmse |
| hh | EBM | 2020 | 2017 | 0 | all_month_rmse |
| hh | EBM | 2020 | 2018 | 0 | all_month_rmse |
| hh | EBM | 2020 | 2019 | 0 | all_month_rmse |
| hh | EBM | 2021 | 2018 | 0 | all_month_rmse |
| hh | EBM | 2021 | 2019 | 0 | all_month_rmse |
| hh | EBM | 2021 | 2020 | 0 | all_month_rmse |
| hh | EBM | 2022 | 2019 | 0 | all_month_rmse |
| hh | EBM | 2022 | 2020 | 0 | all_month_rmse |
| hh | EBM | 2022 | 2021 | 0 | all_month_rmse |
| hh | EBM | 2023 | 2020 | 0 | all_month_rmse |
| hh | EBM | 2023 | 2021 | 0 | all_month_rmse |
| hh | EBM | 2024 | 2021 | 0 | all_month_rmse |
| hh | ElasticNet | 2013 | 2010 | 0 | all_month_rmse |
| hh | ElasticNet | 2016 | 2015 | 18 | all_month_rmse |
| hh | ElasticNet | 2017 | 2015 | 18 | all_month_rmse |
| hh | ElasticNet | 2018 | 2015 | 18 | all_month_rmse |
| hh | ElasticNet | 2018 | 2017 | 0 | all_month_rmse |
| hh | ElasticNet | 2019 | 2017 | 0 | all_month_rmse |
| hh | ElasticNet | 2019 | 2018 | 0 | all_month_rmse |
| hh | ElasticNet | 2020 | 2017 | 0 | all_month_rmse |
| hh | ElasticNet | 2020 | 2018 | 0 | all_month_rmse |
| hh | ElasticNet | 2020 | 2019 | 0 | all_month_rmse |
| hh | ElasticNet | 2021 | 2018 | 0 | all_month_rmse |
| hh | ElasticNet | 2021 | 2019 | 0 | all_month_rmse |
| hh | ElasticNet | 2021 | 2020 | 0 | all_month_rmse |
| hh | ElasticNet | 2022 | 2019 | 0 | all_month_rmse |
| hh | ElasticNet | 2022 | 2020 | 0 | all_month_rmse |
| hh | ElasticNet | 2022 | 2021 | 0 | all_month_rmse |
| hh | ElasticNet | 2023 | 2020 | 0 | all_month_rmse |
| hh | ElasticNet | 2023 | 2021 | 0 | all_month_rmse |
| hh | ElasticNet | 2024 | 2021 | 0 | all_month_rmse |
| hh | LightGBM | 2013 | 2010 | 0 | all_month_rmse |
| hh | LightGBM | 2016 | 2015 | 18 | all_month_rmse |
| hh | LightGBM | 2017 | 2015 | 18 | all_month_rmse |
| hh | LightGBM | 2018 | 2015 | 18 | all_month_rmse |
| hh | LightGBM | 2018 | 2017 | 0 | all_month_rmse |
| hh | LightGBM | 2019 | 2017 | 0 | all_month_rmse |
| hh | LightGBM | 2019 | 2018 | 0 | all_month_rmse |
| hh | LightGBM | 2020 | 2017 | 0 | all_month_rmse |
| hh | LightGBM | 2020 | 2018 | 0 | all_month_rmse |
| hh | LightGBM | 2020 | 2019 | 0 | all_month_rmse |
| hh | LightGBM | 2021 | 2018 | 0 | all_month_rmse |
| hh | LightGBM | 2021 | 2019 | 0 | all_month_rmse |
| hh | LightGBM | 2021 | 2020 | 0 | all_month_rmse |
| hh | LightGBM | 2022 | 2019 | 0 | all_month_rmse |
| hh | LightGBM | 2022 | 2020 | 0 | all_month_rmse |
| hh | LightGBM | 2022 | 2021 | 0 | all_month_rmse |
| hh | LightGBM | 2023 | 2020 | 0 | all_month_rmse |
| hh | LightGBM | 2023 | 2021 | 0 | all_month_rmse |
| hh | LightGBM | 2024 | 2021 | 0 | all_month_rmse |
| hh | XGBoost | 2013 | 2010 | 0 | all_month_rmse |
| hh | XGBoost | 2016 | 2015 | 18 | all_month_rmse |
| hh | XGBoost | 2017 | 2015 | 18 | all_month_rmse |
| hh | XGBoost | 2018 | 2015 | 18 | all_month_rmse |
| hh | XGBoost | 2018 | 2017 | 0 | all_month_rmse |
| hh | XGBoost | 2019 | 2017 | 0 | all_month_rmse |
| hh | XGBoost | 2019 | 2018 | 0 | all_month_rmse |
| hh | XGBoost | 2020 | 2017 | 0 | all_month_rmse |
| hh | XGBoost | 2020 | 2018 | 0 | all_month_rmse |
| hh | XGBoost | 2020 | 2019 | 0 | all_month_rmse |
| hh | XGBoost | 2021 | 2018 | 0 | all_month_rmse |
| hh | XGBoost | 2021 | 2019 | 0 | all_month_rmse |
| hh | XGBoost | 2021 | 2020 | 0 | all_month_rmse |
| hh | XGBoost | 2022 | 2019 | 0 | all_month_rmse |
| hh | XGBoost | 2022 | 2020 | 0 | all_month_rmse |
| hh | XGBoost | 2022 | 2021 | 0 | all_month_rmse |
| hh | XGBoost | 2023 | 2020 | 0 | all_month_rmse |
| hh | XGBoost | 2023 | 2021 | 0 | all_month_rmse |
| hh | XGBoost | 2024 | 2021 | 0 | all_month_rmse |
| nfc | EBM | 2013 | 2010 | 0 | all_month_rmse |
| nfc | EBM | 2016 | 2015 | 18 | all_month_rmse |
| nfc | EBM | 2017 | 2015 | 18 | all_month_rmse |
| nfc | EBM | 2018 | 2015 | 18 | all_month_rmse |
| nfc | EBM | 2018 | 2017 | 0 | all_month_rmse |
| nfc | EBM | 2019 | 2017 | 0 | all_month_rmse |
| nfc | EBM | 2019 | 2018 | 0 | all_month_rmse |
| nfc | EBM | 2020 | 2017 | 0 | all_month_rmse |
| nfc | EBM | 2020 | 2018 | 0 | all_month_rmse |
| nfc | EBM | 2020 | 2019 | 0 | all_month_rmse |
| nfc | EBM | 2021 | 2018 | 0 | all_month_rmse |
| nfc | EBM | 2021 | 2019 | 0 | all_month_rmse |
| nfc | EBM | 2021 | 2020 | 0 | all_month_rmse |
| nfc | EBM | 2022 | 2019 | 0 | all_month_rmse |
| nfc | EBM | 2022 | 2020 | 0 | all_month_rmse |
| nfc | EBM | 2022 | 2021 | 0 | all_month_rmse |
| nfc | EBM | 2023 | 2020 | 0 | all_month_rmse |
| nfc | EBM | 2023 | 2021 | 0 | all_month_rmse |
| nfc | EBM | 2024 | 2021 | 0 | all_month_rmse |
| nfc | ElasticNet | 2013 | 2010 | 0 | all_month_rmse |
| nfc | ElasticNet | 2016 | 2015 | 18 | all_month_rmse |
| nfc | ElasticNet | 2017 | 2015 | 18 | all_month_rmse |
| nfc | ElasticNet | 2018 | 2015 | 18 | all_month_rmse |
| nfc | ElasticNet | 2018 | 2017 | 0 | all_month_rmse |
| nfc | ElasticNet | 2019 | 2017 | 0 | all_month_rmse |
| nfc | ElasticNet | 2019 | 2018 | 0 | all_month_rmse |
| nfc | ElasticNet | 2020 | 2017 | 0 | all_month_rmse |
| nfc | ElasticNet | 2020 | 2018 | 0 | all_month_rmse |
| nfc | ElasticNet | 2020 | 2019 | 0 | all_month_rmse |
| nfc | ElasticNet | 2021 | 2018 | 0 | all_month_rmse |
| nfc | ElasticNet | 2021 | 2019 | 0 | all_month_rmse |
| nfc | ElasticNet | 2021 | 2020 | 0 | all_month_rmse |
| nfc | ElasticNet | 2022 | 2019 | 0 | all_month_rmse |
| nfc | ElasticNet | 2022 | 2020 | 0 | all_month_rmse |
| nfc | ElasticNet | 2022 | 2021 | 0 | all_month_rmse |
| nfc | ElasticNet | 2023 | 2020 | 0 | all_month_rmse |
| nfc | ElasticNet | 2023 | 2021 | 0 | all_month_rmse |
| nfc | ElasticNet | 2024 | 2021 | 0 | all_month_rmse |
| nfc | LightGBM | 2013 | 2010 | 0 | all_month_rmse |
| nfc | LightGBM | 2016 | 2015 | 18 | all_month_rmse |
| nfc | LightGBM | 2017 | 2015 | 18 | all_month_rmse |
| nfc | LightGBM | 2018 | 2015 | 18 | all_month_rmse |
| nfc | LightGBM | 2018 | 2017 | 0 | all_month_rmse |
| nfc | LightGBM | 2019 | 2017 | 0 | all_month_rmse |
| nfc | LightGBM | 2019 | 2018 | 0 | all_month_rmse |
| nfc | LightGBM | 2020 | 2017 | 0 | all_month_rmse |
| nfc | LightGBM | 2020 | 2018 | 0 | all_month_rmse |
| nfc | LightGBM | 2020 | 2019 | 0 | all_month_rmse |
| nfc | LightGBM | 2021 | 2018 | 0 | all_month_rmse |
| nfc | LightGBM | 2021 | 2019 | 0 | all_month_rmse |
| nfc | LightGBM | 2021 | 2020 | 0 | all_month_rmse |
| nfc | LightGBM | 2022 | 2019 | 0 | all_month_rmse |
| nfc | LightGBM | 2022 | 2020 | 0 | all_month_rmse |
| nfc | LightGBM | 2022 | 2021 | 0 | all_month_rmse |
| nfc | LightGBM | 2023 | 2020 | 0 | all_month_rmse |
| nfc | LightGBM | 2023 | 2021 | 0 | all_month_rmse |
| nfc | LightGBM | 2024 | 2021 | 0 | all_month_rmse |
| nfc | XGBoost | 2013 | 2010 | 0 | all_month_rmse |
| nfc | XGBoost | 2016 | 2015 | 18 | all_month_rmse |
| nfc | XGBoost | 2017 | 2015 | 18 | all_month_rmse |
| nfc | XGBoost | 2018 | 2015 | 18 | all_month_rmse |
| nfc | XGBoost | 2018 | 2017 | 0 | all_month_rmse |
| nfc | XGBoost | 2019 | 2017 | 0 | all_month_rmse |
| nfc | XGBoost | 2019 | 2018 | 0 | all_month_rmse |
| nfc | XGBoost | 2020 | 2017 | 0 | all_month_rmse |
| nfc | XGBoost | 2020 | 2018 | 0 | all_month_rmse |
| nfc | XGBoost | 2020 | 2019 | 0 | all_month_rmse |
| nfc | XGBoost | 2021 | 2018 | 0 | all_month_rmse |
| nfc | XGBoost | 2021 | 2019 | 0 | all_month_rmse |
| nfc | XGBoost | 2021 | 2020 | 0 | all_month_rmse |
| nfc | XGBoost | 2022 | 2019 | 0 | all_month_rmse |
| nfc | XGBoost | 2022 | 2020 | 0 | all_month_rmse |
| nfc | XGBoost | 2022 | 2021 | 0 | all_month_rmse |
| nfc | XGBoost | 2023 | 2020 | 0 | all_month_rmse |
| nfc | XGBoost | 2023 | 2021 | 0 | all_month_rmse |
| nfc | XGBoost | 2024 | 2021 | 0 | all_month_rmse |

## ECM Fold-Specific Long-Run Coefficients

| target | test_year | ref_rate | n_long_run_train | long_run_beta | long_run_train_start | long_run_train_end |
| --- | --- | --- | --- | --- | --- | --- |
| nfc | 2013 | policy_rate | 1836 | 0.7087496131156497 | 2003-01-01 | 2012-12-01 |
| nfc | 2013 | euribor_3m | 1836 | 0.5622049794509063 | 2003-01-01 | 2012-12-01 |
| nfc | 2014 | policy_rate | 2040 | 0.6880540504317787 | 2003-01-01 | 2013-12-01 |
| nfc | 2014 | euribor_3m | 2040 | 0.5415799410781301 | 2003-01-01 | 2013-12-01 |
| nfc | 2015 | policy_rate | 2256 | 0.6650044298745907 | 2003-01-01 | 2014-12-01 |
| nfc | 2015 | euribor_3m | 2256 | 0.5422401818203009 | 2003-01-01 | 2014-12-01 |
| nfc | 2016 | policy_rate | 2484 | 0.6907906984743573 | 2003-01-01 | 2015-12-01 |
| nfc | 2016 | euribor_3m | 2484 | 0.5699231546548482 | 2003-01-01 | 2015-12-01 |
| nfc | 2017 | policy_rate | 2712 | 0.7281051053462877 | 2003-01-01 | 2016-12-01 |
| nfc | 2017 | euribor_3m | 2712 | 0.601050915573369 | 2003-01-01 | 2016-12-01 |
| nfc | 2018 | policy_rate | 2940 | 0.7610925863459743 | 2003-01-01 | 2017-12-01 |
| nfc | 2018 | euribor_3m | 2940 | 0.6275358247001654 | 2003-01-01 | 2017-12-01 |
| nfc | 2019 | policy_rate | 3168 | 0.7905290756319239 | 2003-01-01 | 2018-12-01 |
| nfc | 2019 | euribor_3m | 3168 | 0.6512402681171963 | 2003-01-01 | 2018-12-01 |
| nfc | 2020 | policy_rate | 3396 | 0.8149183992047906 | 2003-01-01 | 2019-12-01 |
| nfc | 2020 | euribor_3m | 3396 | 0.6702247828918442 | 2003-01-01 | 2019-12-01 |
| nfc | 2021 | policy_rate | 3624 | 0.8400925272817157 | 2003-01-01 | 2020-12-01 |
| nfc | 2021 | euribor_3m | 3624 | 0.6889901195440862 | 2003-01-01 | 2020-12-01 |
| nfc | 2022 | policy_rate | 3852 | 0.8627250022128539 | 2003-01-01 | 2021-12-01 |
| nfc | 2022 | euribor_3m | 3852 | 0.7043302550236106 | 2003-01-01 | 2021-12-01 |
| nfc | 2023 | policy_rate | 4080 | 0.8715794214337307 | 2003-01-01 | 2022-12-01 |
| nfc | 2023 | euribor_3m | 4080 | 0.709323904124062 | 2003-01-01 | 2022-12-01 |
| nfc | 2024 | policy_rate | 4308 | 0.8158667034097082 | 2003-01-01 | 2023-12-01 |
| nfc | 2024 | euribor_3m | 4308 | 0.7040546084073889 | 2003-01-01 | 2023-12-01 |
| nfc | 2025 | policy_rate | 4536 | 0.7666431277989716 | 2003-01-01 | 2024-12-01 |
| nfc | 2025 | euribor_3m | 4536 | 0.7028565035813328 | 2003-01-01 | 2024-12-01 |
| hh | 2013 | policy_rate | 1836 | 0.6123082144050994 | 2003-01-01 | 2012-12-01 |
| hh | 2013 | euribor_3m | 1836 | 0.47915643919287043 | 2003-01-01 | 2012-12-01 |
| hh | 2014 | policy_rate | 2040 | 0.618832093212383 | 2003-01-01 | 2013-12-01 |
| hh | 2014 | euribor_3m | 2040 | 0.4823381950119615 | 2003-01-01 | 2013-12-01 |
| hh | 2015 | policy_rate | 2256 | 0.6198492818120713 | 2003-01-01 | 2014-12-01 |
| hh | 2015 | euribor_3m | 2256 | 0.49799720761695276 | 2003-01-01 | 2014-12-01 |
| hh | 2016 | policy_rate | 2484 | 0.6546413288537494 | 2003-01-01 | 2015-12-01 |
| hh | 2016 | euribor_3m | 2484 | 0.5324672098349555 | 2003-01-01 | 2015-12-01 |
| hh | 2017 | policy_rate | 2712 | 0.69434717621132 | 2003-01-01 | 2016-12-01 |
| hh | 2017 | euribor_3m | 2712 | 0.566322880627434 | 2003-01-01 | 2016-12-01 |
| hh | 2018 | policy_rate | 2940 | 0.7251003782082173 | 2003-01-01 | 2017-12-01 |
| hh | 2018 | euribor_3m | 2940 | 0.5916408219558268 | 2003-01-01 | 2017-12-01 |
| hh | 2019 | policy_rate | 3168 | 0.7505883614393152 | 2003-01-01 | 2018-12-01 |
| hh | 2019 | euribor_3m | 3168 | 0.6126050401882867 | 2003-01-01 | 2018-12-01 |
| hh | 2020 | policy_rate | 3396 | 0.774466533370205 | 2003-01-01 | 2019-12-01 |
| hh | 2020 | euribor_3m | 3396 | 0.6318579338255048 | 2003-01-01 | 2019-12-01 |
| hh | 2021 | policy_rate | 3624 | 0.8026266092537198 | 2003-01-01 | 2020-12-01 |
| hh | 2021 | euribor_3m | 3624 | 0.6540957901463553 | 2003-01-01 | 2020-12-01 |
| hh | 2022 | policy_rate | 3852 | 0.8304554491974181 | 2003-01-01 | 2021-12-01 |
| hh | 2022 | euribor_3m | 3852 | 0.675165979779422 | 2003-01-01 | 2021-12-01 |
| hh | 2023 | policy_rate | 4080 | 0.8371045306901317 | 2003-01-01 | 2022-12-01 |
| hh | 2023 | euribor_3m | 4080 | 0.6790096471810756 | 2003-01-01 | 2022-12-01 |
| hh | 2024 | policy_rate | 4308 | 0.7308760957094884 | 2003-01-01 | 2023-12-01 |
| hh | 2024 | euribor_3m | 4308 | 0.6388189658047637 | 2003-01-01 | 2023-12-01 |
| hh | 2025 | policy_rate | 4536 | 0.6379908688485229 | 2003-01-01 | 2024-12-01 |
| hh | 2025 | euribor_3m | 4536 | 0.6038051171700825 | 2003-01-01 | 2024-12-01 |

## Feature Missingness Before Fold-Level Handling

| index | missing_rows |
| --- | --- |
| dpolicy_rate_lag1_x_npl_ratio | 1380 |
| dpolicy_rate_lag3_x_npl_ratio | 1380 |
| dpolicy_rate_lag2_x_npl_ratio | 1380 |
| npl_ratio | 1380 |
| dpolicy_rate_x_npl_ratio | 1380 |
| dpolicy_rate_x_capital_ratio | 1308 |
| dpolicy_rate_lag3_x_capital_ratio | 1308 |
| dpolicy_rate_lag1_x_capital_ratio | 1308 |
| dpolicy_rate_lag2_x_capital_ratio | 1308 |
| capital_ratio | 1308 |
| dpolicy_rate_lag1_x_hhi | 612 |
| dpolicy_rate_x_hhi | 612 |
| dpolicy_rate_lag2_x_hhi | 612 |
| hhi | 612 |
| dpolicy_rate_lag3_x_hhi | 612 |
| dlending_rate_hh_lag1 | 518 |
| dlending_rate_nfc_lag1 | 518 |
| lending_rate_nfc_lag1 | 499 |
| lending_rate_hh_lag1 | 499 |
| log_loan_to_gdp_lag1 | 294 |
| dpolicy_rate_lag3_x_sovereign_spread_lag1 | 265 |
| hicp_yoy_lag1 | 247 |
| dpolicy_rate_lag2_x_sovereign_spread_lag1 | 247 |
| dpolicy_rate_lag1_x_sovereign_spread_lag1 | 229 |
| dpolicy_rate_x_sovereign_spread_lag1 | 229 |
| sovereign_spread_lag1 | 229 |
| euribor_vol_lag1 | 57 |
| dpolicy_rate_lag3 | 57 |
| dpolicy_rate_lag3_x_is_zlb_era | 57 |
| dpolicy_rate_lag2_x_is_zlb_era | 38 |
| dpolicy_rate_lag2 | 38 |
| unemployment_lag1 | 19 |
| policy_rate_lag1 | 19 |
| dpolicy_rate_lag1 | 19 |
| dpolicy_rate_lag1_x_is_zlb_era | 19 |
| euribor_3m_lag1 | 19 |
| capital_stale | 0 |
| dpolicy_rate | 0 |
| dpolicy_rate_x_is_zlb_era | 0 |
| is_zlb_era | 0 |
| hhi_imputed | 0 |
| gdp_growth | 0 |
| npl_stale | 0 |

## Feature Set File

`outputs/tables/model_feature_sets.csv` contains the explicit allowlisted features, generated missing indicators for linear models, and country indicators.
