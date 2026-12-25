# 40 matched pairs across 5 tasks and 8 models

Changes compare draft totals with released totals. Input includes cache reads and writes. Fresh input excludes reads and retains writes.

| Group                    | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| ------------------------ | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| All                      | 40    | 22            | 18         | 6             | 2          | +2.7%  | +4.9%       | -5.6%  |
| Both called tools        | 37    | 19            | 18         | 3             | 2          | +14.0% | +16.9%      | +6.0%  |
| Both passed              | 16    | 16            | 16         | 0             | 0          | +29.7% | +33.1%      | +12.3% |
| Both failed              | 16    | 0             | 0          | 0             | 0          | -14.3% | -9.1%       | -1.6%  |
| Excluding two fare tasks | 24    | 16            | 15         | 3             | 2          | -0.4%  | -4.6%       | -14.2% |

| Group             | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| ----------------- | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| claude-haiku-5.5  | 5     | 4             | 4          | 0             | 0          | +8.7%  | +9.8%       | +15.2% |
| claude-sonnet-5.6 | 5     | 3             | 3          | 0             | 0          | +3.6%  | -3.9%       | +3.9%  |
| gpt-6-luna        | 5     | 4             | 3          | 1             | 0          | -12.3% | -16.3%      | -20.9% |
| gpt-6.1-sol       | 5     | 1             | 0          | 1             | 0          | -23.0% | +10.9%      | -19.4% |
| gpt-6.1-terra     | 5     | 1             | 0          | 1             | 0          | +0.3%  | -6.4%       | +12.1% |
| grok-4.7          | 5     | 5             | 4          | 1             | 0          | +14.9% | +26.7%      | -19.8% |
| mai-code-2        | 5     | 3             | 2          | 1             | 0          | -4.2%  | -9.2%       | -10.4% |
| mai-code-2-flash  | 5     | 1             | 2          | 1             | 2          | +22.5% | +14.0%      | +2.4%  |

| Group                           | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| ------------------------------- | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| ptc_chain_1                     | 8     | 6             | 5          | 1             | 0          | -11.9% | -18.8%      | -20.5% |
| ptc_code_2                      | 8     | 5             | 5          | 1             | 1          | -1.3%  | -23.1%      | -4.8%  |
| ptc_combined_4                  | 8     | 5             | 5          | 1             | 1          | +6.9%  | +14.5%      | -17.3% |
| ptc_multi_group_dinner_0        | 8     | 5             | 2          | 3             | 0          | +4.8%  | +8.9%       | +16.3% |
| ptc_yelp_uber_food_boba_route_0 | 8     | 1             | 1          | 0             | 0          | +9.7%  | +27.4%      | +2.9%  |

| Live totals                               | Released  | Draft     | Change  |
| ----------------------------------------- | --------- | --------- | ------- |
| Input tokens                              | 3,200,988 | 3,288,100 | +2.7%   |
| Excluding cache reads                     | 572,513   | 600,704   | +4.9%   |
| Cache reads                               | 2,628,475 | 2,687,396 | +2.2%   |
| Output tokens                             | 68,085    | 64,283    | -5.6%   |
| Code Mode cells                           | 284       | 255       | -10.2%  |
| Cells with multiple completed MCP calls   | 132       | 126       | -4.5%   |
| Code Mode errors                          | 37        | 29        | -21.6%  |
| Rejected before dispatch                  | 1         | 0         | -100.0% |
| Interrupted promises                      | 20        | 13        | -35.0%  |
| Interrupted without MCP reply             | 4         | 0         | -100.0% |
| MCP calls                                 | 1,217     | 1,250     | +2.7%   |
| Tool errors                               | 9         | 13        | +44.4%  |
| Discovery response bytes                  | 1,037,168 | 1,037,168 | 0.0%    |
| Call response bytes for live trajectories | 1,324,654 | 872,087   | -34.2%  |

Input fell in 22 of 40 pairs. The median paired change was -4.1%.

Input excluding cache reads fell in 21 of 40 pairs. The median paired change was -4.5%.

## Sensitivity to task selection

Each of 20,000 bootstrap draws resamples tasks with replacement and keeps all models together for a task. This describes sensitivity to the selected tasks. It cannot estimate repeated-run variability or generalization to new models.

| Measure                   | 2.5th percentile | 97.5th percentile |
| ------------------------- | ---------------- | ----------------- |
| Pass rate change (points) | -25.0            | +0.0              |
| Input change (%)          | -5.8             | +7.8              |
| Excluding cache reads (%) | -15.5            | +19.0             |

## Same successful values replayed through both SDK encodings

Released bytes include the default compatibility text. The last two columns use a separate released replay with just `OK` for text. Both changes compare draft bytes with the respective released total. Draft smaller counts calls against the default.

| JSON value size      | Calls | Released bytes | Draft bytes | Change | Draft smaller | Short text bytes | vs. short text |
| -------------------- | ----- | -------------- | ----------- | ------ | ------------- | ---------------- | -------------- |
| All                  | 2445  | 2,599,298      | 1,720,362   | -33.8% | 650           | 1,465,565        | +17.4%         |
| Below 256 bytes      | 2016  | 809,578        | 838,705     | +3.6%  | 221           | 596,602          | +40.6%         |
| 256 to 1,023 bytes   | 246   | 336,976        | 186,984     | -44.5% | 246           | 181,277          | +3.1%          |
| At least 1,024 bytes | 183   | 1,452,744      | 694,673     | -52.2% | 183           | 687,686          | +1.0%          |
