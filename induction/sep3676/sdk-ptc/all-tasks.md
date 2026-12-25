# 46 matched pairs across 23 tasks and 2 models

Changes compare draft totals with released totals. Input includes cache reads and writes. Fresh input excludes reads and retains writes.

| Group                    | Pairs | Released pass | Draft pass | Released only | Draft only | Input | Fresh input | Output |
| ------------------------ | ----- | ------------- | ---------- | ------------- | ---------- | ----- | ----------- | ------ |
| All                      | 46    | 19            | 22         | 2             | 5          | +2.5% | +1.9%       | +9.8%  |
| Both called tools        | 45    | 19            | 21         | 2             | 4          | 0.0%  | -0.1%       | +8.6%  |
| Both passed              | 17    | 17            | 17         | 0             | 0          | -0.9% | -0.8%       | +3.6%  |
| Both failed              | 22    | 0             | 0          | 0             | 0          | +1.9% | +1.4%       | +11.4% |
| Excluding two fare tasks | 42    | 17            | 21         | 1             | 5          | +3.4% | +3.0%       | +8.8%  |

| Group            | Pairs | Released pass | Draft pass | Released only | Draft only | Input | Fresh input | Output |
| ---------------- | ----- | ------------- | ---------- | ------------- | ---------- | ----- | ----------- | ------ |
| claude-haiku-5.5 | 23    | 13            | 15         | 1             | 3          | +5.7% | +2.2%       | +10.6% |
| gpt-6.1-terra    | 23    | 6             | 7          | 1             | 2          | -1.6% | +1.7%       | +7.9%  |

| Group                             | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| --------------------------------- | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| ptc_chain_0                       | 2     | 2             | 2          | 0             | 0          | -13.6% | -1.5%       | -3.3%  |
| ptc_chain_1                       | 2     | 1             | 1          | 0             | 0          | -15.2% | +7.0%       | -20.8% |
| ptc_chain_2                       | 2     | 2             | 2          | 0             | 0          | -12.9% | -17.6%      | -12.5% |
| ptc_chain_3                       | 2     | 1             | 2          | 0             | 1          | +82.0% | +81.4%      | +58.8% |
| ptc_chain_4                       | 2     | 2             | 2          | 0             | 0          | -8.3%  | +7.6%       | -13.4% |
| ptc_chain_5                       | 2     | 0             | 0          | 0             | 0          | +19.1% | -3.0%       | +4.4%  |
| ptc_chain_6                       | 2     | 2             | 2          | 0             | 0          | -9.5%  | -4.1%       | -13.3% |
| ptc_chain_7                       | 2     | 1             | 1          | 0             | 0          | +35.1% | +20.0%      | +9.5%  |
| ptc_chain_8                       | 2     | 0             | 0          | 0             | 0          | -3.3%  | +16.8%      | +5.2%  |
| ptc_chain_9                       | 2     | 0             | 1          | 0             | 1          | +25.5% | -13.4%      | +17.1% |
| ptc_code_1                        | 2     | 0             | 0          | 0             | 0          | +15.8% | -4.7%       | +7.2%  |
| ptc_code_2                        | 2     | 1             | 1          | 0             | 0          | +1.2%  | -15.6%      | +16.6% |
| ptc_code_4                        | 2     | 0             | 0          | 0             | 0          | +50.5% | +29.9%      | +68.9% |
| ptc_combined_0                    | 2     | 1             | 0          | 1             | 0          | -36.2% | -18.1%      | +8.0%  |
| ptc_combined_1                    | 2     | 1             | 1          | 0             | 0          | +12.8% | +0.8%       | +12.9% |
| ptc_combined_2                    | 2     | 0             | 0          | 0             | 0          | +0.4%  | +16.6%      | +8.1%  |
| ptc_combined_3                    | 2     | 1             | 1          | 0             | 0          | -6.3%  | -13.1%      | -9.5%  |
| ptc_combined_4                    | 2     | 1             | 1          | 0             | 0          | +31.9% | +17.2%      | +24.5% |
| ptc_multi_group_dinner_0          | 2     | 2             | 1          | 1             | 0          | +4.2%  | +36.0%      | -9.1%  |
| ptc_multi_meeting_point_0         | 2     | 0             | 1          | 0             | 1          | +39.5% | +49.2%      | +1.7%  |
| ptc_yelp_uber_food_boba_route_0   | 2     | 0             | 0          | 0             | 0          | -12.2% | -31.3%      | +42.7% |
| ptc_yelp_uber_pareto_chinese_0    | 2     | 1             | 2          | 0             | 1          | -25.6% | -25.2%      | +39.0% |
| ptc_yelp_uber_supermarket_route_0 | 2     | 0             | 1          | 0             | 1          | -20.6% | -8.5%       | +6.4%  |

| Live totals                               | Released  | Draft     | Change |
| ----------------------------------------- | --------- | --------- | ------ |
| Input tokens                              | 3,267,569 | 3,347,861 | +2.5%  |
| Excluding cache reads                     | 533,956   | 544,288   | +1.9%  |
| Cache reads                               | 2,733,613 | 2,803,573 | +2.6%  |
| Output tokens                             | 61,676    | 67,734    | +9.8%  |
| Code Mode cells                           | 250       | 267       | +6.8%  |
| Cells with multiple completed MCP calls   | 124       | 124       | 0.0%   |
| Code Mode errors                          | 8         | 8         | 0.0%   |
| Rejected before dispatch                  | 9         | 1         | -88.9% |
| Interrupted promises                      | 3         | 5         | +66.7% |
| Interrupted without MCP reply             | 0         | 0         | n/a    |
| MCP calls                                 | 953       | 951       | -0.2%  |
| Tool errors                               | 4         | 7         | +75.0% |
| Discovery response bytes                  | 1,175,100 | 1,175,100 | 0.0%   |
| Call response bytes for live trajectories | 1,226,954 | 753,783   | -38.6% |

Input fell in 24 of 46 pairs. The median paired change was -0.9%.

Input excluding cache reads fell in 23 of 46 pairs. The median paired change was -0.4%.

## Sensitivity to task selection

Each of 20,000 bootstrap draws resamples tasks with replacement and keeps all models together for a task. This describes sensitivity to the selected tasks. It cannot estimate repeated-run variability or generalization to new models.

| Measure                   | 2.5th percentile | 97.5th percentile |
| ------------------------- | ---------------- | ----------------- |
| Pass rate change (points) | -4.3             | +17.4             |
| Input change (%)          | -8.7             | +14.7             |
| Excluding cache reads (%) | -6.6             | +11.7             |

## Same successful values replayed through both SDK encodings

Released bytes include the default compatibility text. The last two columns use a separate released replay with just `OK` for text. Both changes compare draft bytes with the respective released total. Draft smaller counts calls against the default.

| JSON value size      | Calls | Released bytes | Draft bytes | Change | Draft smaller | Short text bytes | vs. short text |
| -------------------- | ----- | -------------- | ----------- | ------ | ------------- | ---------------- | -------------- |
| All                  | 1893  | 2,457,810      | 1,487,025   | -39.5% | 829           | 1,341,833        | +10.8%         |
| Below 256 bytes      | 1414  | 579,800        | 554,954     | -4.3%  | 350           | 423,195          | +31.1%         |
| 256 to 1,023 bytes   | 308   | 411,629        | 229,698     | -44.2% | 308           | 223,197          | +2.9%          |
| At least 1,024 bytes | 171   | 1,466,381      | 702,373     | -52.1% | 171           | 695,441          | +1.0%          |
