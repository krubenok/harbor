# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 23/32 | 0.831      | $0.30449 | $0.01324 | 1335586 | 207352 | 57325     |
| Both  | legacy | guide   | 22/32 | 0.845      | $0.26886 | $0.01222 | 1411904 | 177465 | 53917     |
| Both  | typed  | search  | 23/32 | 0.860      | $0.31297 | $0.01361 | 1372644 | 226368 | 55099     |
| Both  | typed  | guide   | 24/32 | 0.876      | $0.30319 | $0.01263 | 1502508 | 196098 | 60074     |
| Haiku | legacy | search  | 11/16 | 0.800      | $0.03665 | $0.00333 | 758244  | 114412 | 31822     |
| Haiku | legacy | guide   | 11/16 | 0.833      | $0.03462 | $0.00315 | 653930  | 105039 | 32016     |
| Haiku | typed  | search  | 12/16 | 0.863      | $0.03680 | $0.00307 | 689339  | 119344 | 32371     |
| Haiku | typed  | guide   | 12/16 | 0.894      | $0.03758 | $0.00313 | 719389  | 104188 | 36828     |
| Terra | legacy | search  | 12/16 | 0.863      | $0.26784 | $0.02232 | 577342  | 92940  | 25503     |
| Terra | legacy | guide   | 11/16 | 0.856      | $0.23424 | $0.02129 | 757974  | 72426  | 21901     |
| Terra | typed  | search  | 11/16 | 0.856      | $0.27617 | $0.02511 | 683305  | 107024 | 22728     |
| Terra | typed  | guide   | 12/16 | 0.858      | $0.26561 | $0.02213 | 783119  | 91910  | 23246     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp        | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | ------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed search  | typed guide  | 1/0          | +3.1    | [+0.0, +9.4]  | 23/32   | -3.1%  | [-19.8, +9.8]  | -7.2%    | [-25.0, +7.7]  |
| legacy search | typed guide  | 1/0          | +3.1    | [+0.0, +9.4]  | 18/32   | -0.4%  | [-16.5, +11.3] | -4.6%    | [-16.5, +0.8]  |
| legacy guide  | typed guide  | 2/0          | +6.2    | [+0.0, +15.6] | 15/32   | +12.8% | [-3.7, +26.9]  | +3.4%    | [-16.7, +21.8] |
| legacy search | legacy guide | 1/2          | -3.1    | [-12.5, +6.2] | 18/32   | -11.7% | [-26.1, -2.0]  | -7.7%    | [-23.6, +9.9]  |
| legacy search | typed search | 1/1          | +0.0    | [-9.4, +9.4]  | 14/32   | +2.8%  | [-3.8, +10.9]  | +2.8%    | [-10.9, +22.2] |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed guide  | +9.5%  | -13.4% | +9.0%     | -2.0%      | +12.2%   | -3.1%          | 23 (+4.2%)         |
| legacy search | typed guide  | +12.5% | -5.4%  | +4.8%     | -0.3%      | +24.2%   | -0.4%          | 23 (+1.8%)         |
| legacy guide  | typed guide  | +6.4%  | +10.5% | +11.4%    | +11.9%     | +4.3%    | +12.8%         | 22 (+6.9%)         |
| legacy search | legacy guide | +5.7%  | -14.4% | -5.9%     | -10.9%     | +19.1%   | -11.8%         | 21 (-5.1%)         |
| legacy search | typed search | +2.8%  | +9.2%  | -3.9%     | +1.7%      | +10.7%   | +2.8%          | 22 (-2.6%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out   | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | --------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed guide | -6.2%              | [-13.5%, -0.6%] | 32    | -3.1%  | 23          | 24         |
| legacy search | typed guide | -5.1%              | [-10.2%, +1.8%] | 32    | -0.4%  | 23          | 24         |
| legacy guide  | typed guide | +0.1%              | [+7.1%, +14.9%] | 31    | +11.8% | 22          | 23         |

## Sensitivity to incomplete client traces

The main totals include every attempt. This diagnostic removes whole tasks with an empty catalog, [background repeats or cutoffs](reproduction.md#background-jobs), across both models. It measures how much the comparisons depend on these traces.

Affected tasks include `ptc_calendar_pairing_frequency_0`, `ptc_grocery_gift_card_0`.

| SDK    | Catalog | Empty catalog | Repeats | Timeout | Timeout after stop | Other tasks pass | Other tasks USD |
| ------ | ------- | ------------- | ------- | ------- | ------------------ | ---------------- | --------------- |
| legacy | search  | 0             | 52      | 0       | 1                  | 20/28            | $0.18793        |
| typed  | search  | 0             | 0       | 0       | 0                  | 19/28            | $0.20046        |
| legacy | guide   | 1             | 0       | 0       | 0                  | 19/28            | $0.15290        |
| typed  | guide   | 0             | 2       | 0       | 0                  | 20/28            | $0.17052        |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 42605   | 14720     | 177   | 51     | 1387      | 0      |
| Both  | legacy | guide   | 42698   | 11219     | 181   | 53     | 1360      | 1      |
| Both  | typed  | search  | 43259   | 11840     | 170   | 51     | 1543      | 0      |
| Both  | typed  | guide   | 46793   | 13281     | 187   | 51     | 1544      | 0      |
| Haiku | legacy | search  | 25313   | 6509      | 84    | 23     | 486       | 0      |
| Haiku | legacy | guide   | 25508   | 6508      | 83    | 23     | 508       | 1      |
| Haiku | typed  | search  | 26354   | 6017      | 83    | 23     | 825       | 0      |
| Haiku | typed  | guide   | 28959   | 7869      | 95    | 21     | 870       | 0      |
| Terra | legacy | search  | 17292   | 8211      | 93    | 28     | 901       | 0      |
| Terra | legacy | guide   | 17190   | 4711      | 98    | 30     | 852       | 0      |
| Terra | typed  | search  | 16905   | 5823      | 87    | 28     | 718       | 0      |
| Terra | typed  | guide   | 17834   | 5412      | 92    | 30     | 674       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 98712         | 168960            | 6/42           | 5           | 428812         | 4           | 2           | 2              |
| typed  | search  | 97528         | 187623            | 5/42           | 3           | 505652         | 7           | 3           | 1              |
| legacy | guide   | 97835         | 86956             | 39/40          | 5           | 333985         | 3           | 154         | 5              |
| typed  | guide   | 99424         | 79970             | 38/40          | 7           | 385331         | 3           | 32          | 2              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 47           | 38       | 7      | 6/9               | 4           | 1           |
| typed  | search  | 45           | 39       | 8      | 5/7               | 3           | 0           |
| legacy | guide   | 45           | 1        | 0      | 0/8               | 2           | 0           |
| typed  | guide   | 47           | 1        | 0      | 0/7               | 2           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.130402   | $0.030658   | $0.143426 | 3247             | $0.000344     | $0.304830   |
| typed  | search  | $0.148628   | $0.034514   | $0.129826 | 2690             | $0.000285     | $0.313253   |
| legacy | guide   | $0.103584   | $0.039766   | $0.125513 | 1224             | $0.000131     | $0.268994   |
| typed  | guide   | $0.127836   | $0.040712   | $0.134644 | 2611             | $0.000280     | $0.303473   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
