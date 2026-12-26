# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 37/68 | 0.731      | $0.84583 | $0.02286 | 4331358 | 660561 | 126839    |
| Both  | legacy | guide   | 38/68 | 0.742      | $0.65150 | $0.01714 | 3583077 | 488298 | 120151    |
| Both  | typed  | search  | 42/68 | 0.796      | $0.81314 | $0.01936 | 4097250 | 646242 | 125369    |
| Both  | typed  | guide   | 40/68 | 0.740      | $0.67771 | $0.01694 | 3666014 | 497871 | 123876    |
| Haiku | legacy | search  | 19/34 | 0.732      | $0.09994 | $0.00526 | 2370661 | 328025 | 77045     |
| Haiku | legacy | guide   | 22/34 | 0.801      | $0.08865 | $0.00403 | 1942152 | 267426 | 76968     |
| Haiku | typed  | search  | 23/34 | 0.826      | $0.09836 | $0.00428 | 2151285 | 322138 | 79627     |
| Haiku | typed  | guide   | 22/34 | 0.764      | $0.08979 | $0.00408 | 1982855 | 263590 | 79319     |
| Terra | legacy | search  | 18/34 | 0.729      | $0.74589 | $0.04144 | 1960697 | 332536 | 49794     |
| Terra | legacy | guide   | 16/34 | 0.682      | $0.56285 | $0.03518 | 1640925 | 220872 | 43183     |
| Terra | typed  | search  | 19/34 | 0.767      | $0.71478 | $0.03762 | 1945965 | 324104 | 45742     |
| Terra | typed  | guide   | 18/34 | 0.716      | $0.58792 | $0.03266 | 1683159 | 234281 | 44557     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp        | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | ------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed search  | typed guide  | 3/5          | -2.9    | [-11.8, +4.4] | 51/68   | -16.7% | [-26.9, -5.9]  | -12.5%   | [-27.3, +4.0]  |
| legacy search | typed guide  | 4/1          | +4.4    | [-1.5, +10.3] | 47/68   | -19.9% | [-30.1, -9.0]  | -25.9%   | [-36.7, -16.4] |
| legacy guide  | typed guide  | 4/2          | +2.9    | [-4.4, +10.3] | 34/68   | +4.0%  | [-4.7, +12.6]  | -1.2%    | [-17.4, +15.2] |
| legacy search | legacy guide | 5/4          | +1.5    | [-7.4, +10.3] | 52/68   | -23.0% | [-30.3, -15.6] | -25.0%   | [-38.3, -11.3] |
| legacy search | typed search | 7/2          | +7.4    | [-1.5, +16.2] | 35/68   | -3.9%  | [-10.3, +2.0]  | -15.3%   | [-32.3, +1.1]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed guide  | -10.5% | -23.0% | -1.2%     | -15.4%     | -11.8%   | -16.7%         | 37 (-4.8%)         |
| legacy search | typed guide  | -15.4% | -24.6% | -2.3%     | -18.8%     | -13.7%   | -19.9%         | 36 (-5.3%)         |
| legacy guide  | typed guide  | +2.3%  | +2.0%  | +3.1%     | +3.9%      | +2.6%    | +4.1%          | 36 (+7.1%)         |
| legacy search | legacy guide | -17.3% | -26.1% | -5.3%     | -21.9%     | -15.9%   | -23.0%         | 33 (-11.3%)        |
| legacy search | typed search | -5.4%  | -2.2%  | -1.2%     | -4.0%      | -2.2%    | -3.9%          | 35 (-0.9%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out    | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | ---------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed guide | -12.5%             | [-21.6%, -13.5%] | 67    | -16.4% | 41          | 40         |
| legacy search | typed guide | -15.1%             | [-25.0%, -17.3%] | 67    | -19.9% | 37          | 40         |
| legacy guide  | typed guide | -0.1%              | [+1.3%, +5.5%]   | 66    | +3.6%  | 38          | 39         |

## Sensitivity to incomplete client traces

The main totals include every attempt. This diagnostic removes whole tasks with an empty catalog, [background repeats or cutoffs](reproduction.md#background-jobs), across both models. It measures how much the comparisons depend on these traces.

Affected tasks include `ptc_calendar_pairing_frequency_0`, `ptc_grocery_gift_card_0`.

| SDK    | Catalog | Empty catalog | Repeats | Timeout | Timeout after stop | Other tasks pass | Other tasks USD |
| ------ | ------- | ------------- | ------- | ------- | ------------------ | ---------------- | --------------- |
| legacy | search  | 0             | 52      | 0       | 1                  | 34/64            | $0.72927        |
| typed  | search  | 0             | 0       | 0       | 0                  | 38/64            | $0.70064        |
| legacy | guide   | 1             | 0       | 0       | 0                  | 35/64            | $0.53553        |
| typed  | guide   | 0             | 2       | 0       | 0                  | 36/64            | $0.54504        |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 92114   | 34725     | 435   | 185    | 2086      | 1      |
| Both  | legacy | guide   | 90995   | 29156     | 425   | 164    | 2006      | 2      |
| Both  | typed  | search  | 93688   | 31681     | 415   | 160    | 2258      | 0      |
| Both  | typed  | guide   | 93990   | 29886     | 434   | 178    | 2145      | 1      |
| Haiku | legacy | search  | 58771   | 18274     | 223   | 72     | 804       | 1      |
| Haiku | legacy | guide   | 58720   | 18248     | 214   | 55     | 812       | 2      |
| Haiku | typed  | search  | 60706   | 18921     | 215   | 60     | 1159      | 0      |
| Haiku | typed  | guide   | 60848   | 18471     | 225   | 67     | 1141      | 1      |
| Terra | legacy | search  | 33343   | 16451     | 212   | 113    | 1282      | 0      |
| Terra | legacy | guide   | 32275   | 10908     | 211   | 109    | 1194      | 0      |
| Terra | typed  | search  | 32982   | 12760     | 200   | 100    | 1099      | 0      |
| Terra | typed  | guide   | 33142   | 11415     | 209   | 111    | 1004      | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 207912        | 1027298           | 22/103         | 21          | 1662204        | 11          | 3           | 2              |
| typed  | search  | 206728        | 968791            | 25/91          | 14          | 1660528        | 12          | 10          | 1              |
| legacy | guide   | 209427        | 504013            | 87/88          | 19          | 1003000        | 10          | 155         | 5              |
| typed  | guide   | 210720        | 489238            | 87/90          | 22          | 1054827        | 10          | 34          | 2              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 124          | 88       | 43     | 22/34             | 20          | 8           |
| typed  | search  | 105          | 78       | 26     | 13/20             | 10          | 9           |
| legacy | guide   | 107          | 3        | 1      | 1/20              | 3           | 0           |
| typed  | guide   | 112          | 2        | 1      | 0/16              | 3           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.456501   | $0.101834   | $0.287492 | 6307             | $0.000673     | $0.846501   |
| typed  | search  | $0.445235   | $0.099385   | $0.268524 | 6399             | $0.000684     | $0.813827   |
| legacy | guide   | $0.309348   | $0.087750   | $0.254399 | 3655             | $0.000392     | $0.651889   |
| typed  | guide   | $0.325630   | $0.089637   | $0.262445 | 5674             | $0.000609     | $0.678320   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
