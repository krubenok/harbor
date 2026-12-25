# 36 matched pairs across 18 tasks and 2 models

Changes compare draft totals with released totals. Input includes cache reads and writes. Fresh input excludes reads and retains writes.

| Group             | Pairs | Released pass | Draft pass | Released only | Draft only | Input | Fresh input | Output |
| ----------------- | ----- | ------------- | ---------- | ------------- | ---------- | ----- | ----------- | ------ |
| All               | 36    | 14            | 18         | 1             | 5          | +1.6% | +2.1%       | +8.4%  |
| Both called tools | 35    | 14            | 17         | 1             | 4          | -1.5% | -0.5%       | +6.7%  |
| Both passed       | 13    | 13            | 13         | 0             | 0          | -7.7% | -6.7%       | -1.4%  |
| Both failed       | 17    | 0             | 0          | 0             | 0          | +3.5% | +4.5%       | +8.6%  |

| Group            | Pairs | Released pass | Draft pass | Released only | Draft only | Input | Fresh input | Output |
| ---------------- | ----- | ------------- | ---------- | ------------- | ---------- | ----- | ----------- | ------ |
| claude-haiku-5.5 | 18    | 9             | 11         | 1             | 3          | +4.8% | 0.0%        | +9.0%  |
| gpt-6.1-terra    | 18    | 5             | 7          | 0             | 2          | -2.1% | +4.0%       | +6.8%  |

| Group                             | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| --------------------------------- | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| ptc_chain_0                       | 2     | 2             | 2          | 0             | 0          | -13.6% | -1.5%       | -3.3%  |
| ptc_chain_2                       | 2     | 2             | 2          | 0             | 0          | -12.9% | -17.6%      | -12.5% |
| ptc_chain_3                       | 2     | 1             | 2          | 0             | 1          | +82.0% | +81.4%      | +58.8% |
| ptc_chain_4                       | 2     | 2             | 2          | 0             | 0          | -8.3%  | +7.6%       | -13.4% |
| ptc_chain_5                       | 2     | 0             | 0          | 0             | 0          | +19.1% | -3.0%       | +4.4%  |
| ptc_chain_6                       | 2     | 2             | 2          | 0             | 0          | -9.5%  | -4.1%       | -13.3% |
| ptc_chain_7                       | 2     | 1             | 1          | 0             | 0          | +35.1% | +20.0%      | +9.5%  |
| ptc_chain_8                       | 2     | 0             | 0          | 0             | 0          | -3.3%  | +16.8%      | +5.2%  |
| ptc_chain_9                       | 2     | 0             | 1          | 0             | 1          | +25.5% | -13.4%      | +17.1% |
| ptc_code_1                        | 2     | 0             | 0          | 0             | 0          | +15.8% | -4.7%       | +7.2%  |
| ptc_code_4                        | 2     | 0             | 0          | 0             | 0          | +50.5% | +29.9%      | +68.9% |
| ptc_combined_0                    | 2     | 1             | 0          | 1             | 0          | -36.2% | -18.1%      | +8.0%  |
| ptc_combined_1                    | 2     | 1             | 1          | 0             | 0          | +12.8% | +0.8%       | +12.9% |
| ptc_combined_2                    | 2     | 0             | 0          | 0             | 0          | +0.4%  | +16.6%      | +8.1%  |
| ptc_combined_3                    | 2     | 1             | 1          | 0             | 0          | -6.3%  | -13.1%      | -9.5%  |
| ptc_multi_meeting_point_0         | 2     | 0             | 1          | 0             | 1          | +39.5% | +49.2%      | +1.7%  |
| ptc_yelp_uber_pareto_chinese_0    | 2     | 1             | 2          | 0             | 1          | -25.6% | -25.2%      | +39.0% |
| ptc_yelp_uber_supermarket_route_0 | 2     | 0             | 1          | 0             | 1          | -20.6% | -8.5%       | +6.4%  |

| Live totals                               | Released  | Draft     | Change  |
| ----------------------------------------- | --------- | --------- | ------- |
| Input tokens                              | 2,530,851 | 2,572,464 | +1.6%   |
| Excluding cache reads                     | 416,476   | 425,292   | +2.1%   |
| Cache reads                               | 2,114,375 | 2,147,172 | +1.6%   |
| Output tokens                             | 46,758    | 50,665    | +8.4%   |
| Code Mode cells                           | 191       | 206       | +7.9%   |
| Cells with multiple completed MCP calls   | 94        | 96        | +2.1%   |
| Code Mode errors                          | 6         | 3         | -50.0%  |
| Rejected before dispatch                  | 8         | 1         | -87.5%  |
| Interrupted promises                      | 3         | 0         | -100.0% |
| Interrupted without MCP reply             | 0         | 0         | n/a     |
| MCP calls                                 | 678       | 688       | +1.5%   |
| Tool errors                               | 2         | 1         | -50.0%  |
| Discovery response bytes                  | 915,808   | 915,808   | 0.0%    |
| Call response bytes for live trajectories | 896,244   | 541,766   | -39.6%  |

Input fell in 19 of 36 pairs. The median paired change was -0.9%.

Input excluding cache reads fell in 18 of 36 pairs. The median paired change was +0.0%.

## Sensitivity to task selection

Each of 20,000 bootstrap draws resamples tasks with replacement and keeps all models together for a task. This describes sensitivity to the selected tasks. It cannot estimate repeated-run variability or generalization to new models.

| Measure                   | 2.5th percentile | 97.5th percentile |
| ------------------------- | ---------------- | ----------------- |
| Pass rate change (points) | +0.0             | +22.2             |
| Input change (%)          | -11.1            | +16.3             |
| Excluding cache reads (%) | -6.9             | +13.1             |

## Same successful values replayed through both SDK encodings

Released bytes include the default compatibility text. The last two columns use a separate released replay with just `OK` for text. Both changes compare draft bytes with the respective released total. Draft smaller counts calls against the default.

| JSON value size      | Calls | Released bytes | Draft bytes | Change | Draft smaller | Short text bytes | vs. short text |
| -------------------- | ----- | -------------- | ----------- | ------ | ------------- | ---------------- | -------------- |
| All                  | 1363  | 1,792,100      | 1,071,876   | -40.2% | 663           | 977,234          | +9.7%          |
| Below 256 bytes      | 996   | 413,231        | 384,329     | -7.0%  | 296           | 300,105          | +28.1%         |
| 256 to 1,023 bytes   | 243   | 320,553        | 179,789     | -43.9% | 243           | 174,373          | +3.1%          |
| At least 1,024 bytes | 124   | 1,058,316      | 507,758     | -52.0% | 124           | 502,756          | +1.0%          |
