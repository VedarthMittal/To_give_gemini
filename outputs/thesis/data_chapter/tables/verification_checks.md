# Automated verification checks for the data chapter artifacts.

| check                                            | actual  | expected | status |
| ------------------------------------------------ | ------- | -------- | ------ |
| rows                                             | 5,244   | 5,244    | pass   |
| columns                                          | 23      | 23       | pass   |
| countries                                        | 19      | 19       | pass   |
| months                                           | 276     | 276      | pass   |
| duplicate_country_date_rows                      | 0       | 0        | pass   |
| policy_rate_month_common_max_unique_values       | 1       | 1        | pass   |
| dpolicy_rate_month_common_max_unique_values      | 1       | 1        | pass   |
| is_action_window_month_common_max_unique_values  | 1       | 1        | pass   |
| is_action_window_policy_change_plus_three_months | matches | matches  | pass   |
| missingness_total_reconciles                     | 6,009   | 6,009    | pass   |
| policy_change_months                             | 46      | 46       | pass   |
| action_window_rows                               | 2,128   | 2,128    | pass   |
| npl_stale_rows                                   | 324     | 324      | pass   |
| capital_stale_rows                               | 324     | 324      | pass   |
