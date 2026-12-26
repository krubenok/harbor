# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input  | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------ | ------ | --------- |
| Both  | legacy | search  | 20/22 | 0.932      | $0.15819 | $0.00791 | 644636 | 127013 | 27725     |
| Both  | legacy | pages   | 21/22 | 0.977      | $0.17474 | $0.00832 | 717294 | 129595 | 33943     |
| Both  | typed  | search  | 20/22 | 0.970      | $0.15713 | $0.00786 | 703975 | 135659 | 34028     |
| Both  | typed  | pages   | 21/22 | 0.977      | $0.15345 | $0.00731 | 696384 | 125688 | 34692     |
| Haiku | legacy | search  | 10/11 | 0.909      | $0.01994 | $0.00199 | 353397 | 64803  | 17909     |
| Haiku | legacy | pages   | 11/11 | 1.000      | $0.02266 | $0.00206 | 410581 | 56682  | 24085     |
| Haiku | typed  | search  | 10/11 | 0.985      | $0.02550 | $0.00255 | 449406 | 77638  | 24165     |
| Haiku | typed  | pages   | 10/11 | 0.955      | $0.02479 | $0.00248 | 423144 | 72301  | 24498     |
| Terra | legacy | search  | 10/11 | 0.955      | $0.13825 | $0.01383 | 291239 | 62210  | 9816      |
| Terra | legacy | pages   | 10/11 | 0.955      | $0.15208 | $0.01521 | 306713 | 72913  | 9858      |
| Terra | typed  | search  | 10/11 | 0.955      | $0.13163 | $0.01316 | 254569 | 58021  | 9863      |
| Terra | typed  | pages   | 11/11 | 1.000      | $0.12866 | $0.01170 | 273240 | 53387  | 10194     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | -------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed search  | typed pages  | 1/0          | +4.5    | [+0.0, +13.6]  | 15/22   | -2.3%  | [-29.9, +48.7] | -7.0%    | [-41.1, +47.3] |
| legacy search | typed pages  | 2/1          | +4.5    | [+0.0, +13.6]  | 15/22   | -3.0%  | [-26.7, +41.9] | -7.6%    | [-26.8, +21.1] |
| legacy pages  | typed pages  | 1/1          | +0.0    | [+0.0, +0.0]   | 11/22   | -12.2% | [-26.5, +2.0]  | -12.2%   | [-26.5, +2.0]  |
| legacy search | legacy pages | 1/0          | +4.5    | [+0.0, +13.6]  | 16/22   | +10.5% | [-8.3, +44.2]  | +5.2%    | [-8.3, +24.1]  |
| legacy search | typed search | 1/1          | +0.0    | [-13.6, +13.6] | 12/22   | -0.7%  | [-11.1, +8.0]  | -0.7%    | [-19.3, +24.0] |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ----- | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed pages  | -1.1%  | -7.4% | +2.0%     | -1.7%      | +5.0%    | -2.4%          | 20 (+13.7%)        |
| legacy search | typed pages  | +8.0%  | -1.0% | +25.1%    | -1.9%      | -1.5%    | -3.0%          | 19 (+6.5%)         |
| legacy pages  | typed pages  | -2.9%  | -3.0% | +2.2%     | -10.8%     | -7.4%    | -12.2%         | 20 (-3.9%)         |
| legacy search | legacy pages | +11.3% | +2.0% | +22.4%    | +10.0%     | +6.4%    | +10.5%         | 20 (+13.6%)        |
| legacy search | typed search | +9.2%  | +6.8% | +22.7%    | -0.2%      | -6.2%    | -0.6%          | 19 (-5.8%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out    | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | ---------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed pages | -4.6%              | [-18.2%, +13.7%] | 22    | -2.3%  | 20          | 21         |
| legacy search | typed pages | -5.6%              | [-18.0%, +8.7%]  | 21    | -4.7%  | 20          | 20         |
| legacy pages  | typed pages | +0.0%              | [-15.8%, -3.9%]  | 22    | -12.2% | 21          | 21         |

## Sensitivity to incomplete client traces

The main totals include every attempt. This diagnostic removes whole tasks with an empty catalog, [background repeats or cutoffs](reproduction.md#background-jobs), across both models. It measures how much the comparisons depend on these traces.

Affected tasks include `ptc_grocery_set_cover_0`.

| SDK    | Catalog | Empty catalog | Repeats | Timeout | Timeout after stop | Other tasks pass | Other tasks USD |
| ------ | ------- | ------------- | ------- | ------- | ------------------ | ---------------- | --------------- |
| legacy | search  | 1             | 0       | 0       | 0                  | 19/20            | $0.14813        |
| typed  | search  | 0             | 0       | 0       | 0                  | 18/20            | $0.14840        |
| legacy | pages   | 0             | 0       | 0       | 0                  | 19/20            | $0.14427        |
| typed  | pages   | 0             | 0       | 0       | 0                  | 19/20            | $0.12142        |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 22116   | 5609      | 107   | 32     | 1385      | 1      |
| Both  | legacy | pages   | 25898   | 8045      | 115   | 33     | 1660      | 0      |
| Both  | typed  | search  | 25575   | 8453      | 104   | 29     | 1272      | 0      |
| Both  | typed  | pages   | 25456   | 9236      | 110   | 30     | 1205      | 0      |
| Haiku | legacy | search  | 13791   | 4118      | 50    | 15     | 556       | 1      |
| Haiku | legacy | pages   | 17586   | 6499      | 59    | 15     | 831       | 0      |
| Haiku | typed  | search  | 17263   | 6902      | 54    | 15     | 615       | 0      |
| Haiku | typed  | pages   | 16676   | 7822      | 55    | 14     | 544       | 0      |
| Terra | legacy | search  | 8325    | 1491      | 57    | 17     | 829       | 0      |
| Terra | legacy | pages   | 8312    | 1546      | 56    | 18     | 829       | 0      |
| Terra | typed  | search  | 8312    | 1551      | 50    | 14     | 657       | 0      |
| Terra | typed  | pages   | 8780    | 1414      | 55    | 16     | 661       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 67443         | 131105            | 6/29           | 1           | 287129         | 1           | 1           | 0              |
| typed  | search  | 68377         | 115063            | 4/26           | 2           | 288855         | 1           | 2           | 0              |
| legacy | pages   | 68865         | 105339            | 15/29          | 0           | 291860         | 0           | 1           | 0              |
| typed  | pages   | 68865         | 82489             | 16/28          | 0           | 259494         | 0           | 1           | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 30           | 24       | 5      | 4/7               | 3           | 3           |
| typed  | search  | 28           | 22       | 6      | 5/8               | 3           | 3           |
| legacy | pages   | 29           | 27       | 12     | 11/12             | 4           | 2           |
| typed  | pages   | 28           | 28       | 12     | 12/12             | 4           | 3           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.085817   | $0.014337   | $0.058035 | 1248             | $0.000133     | $0.158322   |
| typed  | search  | $0.082190   | $0.013545   | $0.061398 | 2226             | $0.000236     | $0.157369   |
| legacy | pages   | $0.098181   | $0.015229   | $0.061332 | 1475             | $0.000158     | $0.174900   |
| typed  | pages   | $0.075727   | $0.014501   | $0.063219 | 694              | $0.000073     | $0.153520   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
