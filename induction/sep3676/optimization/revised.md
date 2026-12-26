# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 35/58 | 0.734      | $0.64723 | $0.01849 | 3368503 | 540419 | 97377     |
| Both  | legacy | pages   | 38/58 | 0.773      | $0.64483 | $0.01697 | 3129011 | 507199 | 97842     |
| Both  | typed  | search  | 40/58 | 0.825      | $0.63084 | $0.01577 | 3287451 | 545834 | 101038    |
| Both  | typed  | pages   | 36/58 | 0.757      | $0.58937 | $0.01637 | 2925465 | 456599 | 98976     |
| Haiku | legacy | search  | 19/29 | 0.770      | $0.08184 | $0.00431 | 1873781 | 269252 | 64300     |
| Haiku | legacy | pages   | 21/29 | 0.811      | $0.07562 | $0.00360 | 1654460 | 227489 | 65851     |
| Haiku | typed  | search  | 22/29 | 0.870      | $0.08639 | $0.00393 | 1959887 | 279859 | 69234     |
| Haiku | typed  | pages   | 19/29 | 0.793      | $0.07442 | $0.00392 | 1624681 | 218279 | 66166     |
| Terra | legacy | search  | 16/29 | 0.699      | $0.56539 | $0.03534 | 1494722 | 271167 | 33077     |
| Terra | legacy | pages   | 17/29 | 0.734      | $0.56921 | $0.03348 | 1474551 | 279710 | 31991     |
| Terra | typed  | search  | 18/29 | 0.780      | $0.54445 | $0.03025 | 1327564 | 265975 | 31804     |
| Terra | typed  | pages   | 17/29 | 0.720      | $0.51495 | $0.03029 | 1300784 | 238320 | 32810     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp        | Cheaper | Cost  | 95% cost %    | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | ------------- | ------- | ----- | ------------- | -------- | -------------- |
| typed search  | typed pages  | 1/5          | -6.9    | [-17.2, +1.7] | 44/58   | -6.6% | [-16.3, +5.6] | +3.8%    | [-15.5, +28.6] |
| legacy search | typed pages  | 4/3          | +1.7    | [-5.2, +8.6]  | 45/58   | -8.9% | [-18.4, +2.2] | -11.5%   | [-22.4, -1.0]  |
| legacy pages  | typed pages  | 2/4          | -3.4    | [-10.3, +3.4] | 34/58   | -8.6% | [-16.1, -1.2] | -3.5%    | [-16.2, +11.3] |
| legacy search | legacy pages | 4/1          | +5.2    | [-1.7, +15.5] | 39/58   | -0.4% | [-8.9, +10.2] | -8.2%    | [-24.1, +6.3]  |
| legacy search | typed search | 7/2          | +8.6    | [-1.7, +20.7] | 34/58   | -2.5% | [-9.3, +4.3]  | -14.7%   | [-31.5, +2.0]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed pages  | -11.0% | -16.3% | -2.0%     | -5.9%      | -3.3%    | -6.6%          | 35 (-1.3%)         |
| legacy search | typed pages  | -13.2% | -15.5% | +1.6%     | -8.4%      | -11.7%   | -9.0%          | 32 (-8.9%)         |
| legacy pages  | typed pages  | -6.5%  | -10.0% | +1.2%     | -7.9%      | -9.4%    | -8.6%          | 34 (-10.6%)        |
| legacy search | legacy pages | -7.1%  | -6.1%  | +0.5%     | -0.6%      | -2.5%    | -0.4%          | 34 (+3.0%)         |
| legacy search | typed search | -2.4%  | +1.0%  | +3.8%     | -2.7%      | -8.6%    | -2.5%          | 33 (-8.1%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out   | Pairs | Cost  | Pass before | Pass after |
| ------------- | ----------- | ------------------ | --------------- | ----- | ----- | ----------- | ---------- |
| typed search  | typed pages | -10.9%             | [-10.4%, -3.7%] | 57    | -6.2% | 39          | 36         |
| legacy search | typed pages | -10.8%             | [-12.5%, -6.9%] | 56    | -9.1% | 35          | 35         |
| legacy pages  | typed pages | -3.7%              | [-10.3%, -6.5%] | 57    | -8.6% | 38          | 36         |

## Sensitivity to incomplete client traces

The main totals include every attempt. This diagnostic removes whole tasks with an empty catalog, [background repeats or cutoffs](reproduction.md#background-jobs), across both models. It measures how much the comparisons depend on these traces.

Affected tasks include `ptc_grocery_set_cover_0`.

| SDK    | Catalog | Empty catalog | Repeats | Timeout | Timeout after stop | Other tasks pass | Other tasks USD |
| ------ | ------- | ------------- | ------- | ------- | ------------------ | ---------------- | --------------- |
| legacy | search  | 1             | 0       | 0       | 0                  | 34/56            | $0.63717        |
| typed  | search  | 0             | 0       | 0       | 0                  | 38/56            | $0.62211        |
| legacy | pages   | 0             | 0       | 0       | 0                  | 36/56            | $0.61436        |
| typed  | pages   | 0             | 0       | 0       | 0                  | 34/56            | $0.55734        |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 71467   | 25910     | 361   | 170    | 2037      | 1      |
| Both  | legacy | pages   | 71894   | 25948     | 355   | 134    | 2313      | 1      |
| Both  | typed  | search  | 74701   | 26337     | 350   | 168    | 1967      | 0      |
| Both  | typed  | pages   | 72860   | 26116     | 352   | 133    | 1887      | 1      |
| Haiku | legacy | search  | 48172   | 16128     | 186   | 75     | 878       | 1      |
| Haiku | legacy | pages   | 48833   | 17018     | 185   | 53     | 1122      | 1      |
| Haiku | typed  | search  | 51399   | 17835     | 195   | 75     | 950       | 0      |
| Haiku | typed  | pages   | 48918   | 17248     | 188   | 74     | 871       | 1      |
| Terra | legacy | search  | 23295   | 9782      | 175   | 95     | 1159      | 0      |
| Terra | legacy | pages   | 23061   | 8930      | 170   | 81     | 1191      | 0      |
| Terra | typed  | search  | 23302   | 8502      | 155   | 93     | 1017      | 0      |
| Terra | typed  | pages   | 23942   | 8868      | 164   | 59     | 1016      | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 176347        | 861355            | 20/87          | 12          | 1382126        | 7           | 7           | 8              |
| typed  | search  | 176985        | 892931            | 26/86          | 19          | 1398557        | 8           | 8           | 0              |
| legacy | pages   | 180209        | 754422            | 43/83          | 10          | 1289331        | 4           | 10          | 0              |
| typed  | pages   | 180505        | 686725            | 44/78          | 8           | 1119554        | 7           | 6           | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 99           | 74       | 37     | 20/31             | 15          | 10          |
| typed  | search  | 105          | 67       | 36     | 19/33             | 20          | 13          |
| legacy | pages   | 93           | 82       | 42     | 33/37             | 19          | 6           |
| typed  | pages   | 86           | 73       | 28     | 26/27             | 13          | 6           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.372473   | $0.077223   | $0.197535 | 2423             | $0.000259     | $0.647490   |
| typed  | search  | $0.367324   | $0.069880   | $0.193637 | 4041             | $0.000430     | $0.631271   |
| legacy | pages   | $0.377935   | $0.074012   | $0.192881 | 2068             | $0.000220     | $0.645048   |
| typed  | pages   | $0.325051   | $0.067187   | $0.197133 | 1332             | $0.000140     | $0.589512   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
