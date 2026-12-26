# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 15/36 | 0.614      | $0.48904 | $0.03260 | 2723867 | 413406 | 69652     |
| Both  | legacy | pages   | 17/36 | 0.648      | $0.47009 | $0.02765 | 2411717 | 377604 | 63899     |
| Both  | typed  | search  | 20/36 | 0.736      | $0.47371 | $0.02369 | 2583476 | 410175 | 67010     |
| Both  | typed  | pages   | 15/36 | 0.622      | $0.43592 | $0.02906 | 2229081 | 330911 | 64284     |
| Haiku | legacy | search  | 9/18  | 0.685      | $0.06190 | $0.00688 | 1520384 | 204449 | 46391     |
| Haiku | legacy | pages   | 10/18 | 0.696      | $0.05296 | $0.00530 | 1243879 | 170807 | 41766     |
| Haiku | typed  | search  | 12/18 | 0.799      | $0.06089 | $0.00507 | 1510481 | 202221 | 45069     |
| Haiku | typed  | pages   | 9/18  | 0.695      | $0.04963 | $0.00551 | 1201537 | 145978 | 41668     |
| Terra | legacy | search  | 6/18  | 0.543      | $0.42714 | $0.07119 | 1203483 | 208957 | 23261     |
| Terra | legacy | pages   | 7/18  | 0.599      | $0.41713 | $0.05959 | 1167838 | 206797 | 22133     |
| Terra | typed  | search  | 8/18  | 0.674      | $0.41282 | $0.05160 | 1072995 | 207954 | 21941     |
| Terra | typed  | pages   | 6/18  | 0.549      | $0.38630 | $0.06438 | 1027544 | 184933 | 22616     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost   | 95% cost %    | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | -------------- | ------- | ------ | ------------- | -------- | -------------- |
| typed search  | typed pages  | 0/5          | -13.9   | [-27.8, -2.8]  | 29/36   | -8.0%  | [-15.1, +0.5] | +22.7%   | [-7.0, +81.0]  |
| legacy search | typed pages  | 2/2          | +0.0    | [-11.1, +11.1] | 30/36   | -10.9% | [-19.4, -2.8] | -10.9%   | [-35.1, +12.3] |
| legacy pages  | typed pages  | 1/3          | -5.6    | [-16.7, +5.6]  | 23/36   | -7.3%  | [-15.8, +1.3] | +5.1%    | [-20.3, +37.6] |
| legacy search | legacy pages | 3/1          | +5.6    | [-5.6, +19.4]  | 23/36   | -3.9%  | [-12.3, +5.4] | -15.2%   | [-43.8, +15.0] |
| legacy search | typed search | 6/1          | +13.9   | [-2.8, +30.6]  | 22/36   | -3.1%  | [-11.6, +5.4] | -27.4%   | [-56.1, -1.2]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed pages  | -13.7% | -19.3% | -4.1%     | -7.3%      | -5.5%    | -8.0%          | 15 (-13.4%)        |
| legacy search | typed pages  | -18.2% | -20.0% | -7.7%     | -10.6%     | -14.3%   | -10.9%         | 13 (-21.3%)        |
| legacy pages  | typed pages  | -7.6%  | -12.4% | +0.6%     | -6.8%      | -10.0%   | -7.3%          | 14 (-16.9%)        |
| legacy search | legacy pages | -11.5% | -8.7%  | -8.3%     | -4.1%      | -4.8%    | -3.9%          | 14 (-5.7%)         |
| legacy search | typed search | -5.2%  | -0.8%  | -3.8%     | -3.5%      | -9.3%    | -3.1%          | 14 (-9.9%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out   | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | --------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed pages | -11.4%             | [-10.9%, -6.7%] | 35    | -7.5%  | 19          | 15         |
| legacy search | typed pages | -13.8%             | [-13.3%, -9.1%] | 35    | -10.6% | 15          | 15         |
| legacy pages  | typed pages | -8.0%              | [-9.6%, -5.3%]  | 35    | -7.2%  | 17          | 15         |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 49351   | 20301     | 254   | 138    | 652       | 0      |
| Both  | legacy | pages   | 45996   | 17903     | 240   | 101    | 653       | 1      |
| Both  | typed  | search  | 49126   | 17884     | 246   | 139    | 695       | 0      |
| Both  | typed  | pages   | 47404   | 16880     | 242   | 103    | 682       | 1      |
| Haiku | legacy | search  | 34381   | 12010     | 136   | 60     | 322       | 0      |
| Haiku | legacy | pages   | 31247   | 10519     | 126   | 38     | 291       | 1      |
| Haiku | typed  | search  | 34136   | 10933     | 141   | 60     | 335       | 0      |
| Haiku | typed  | pages   | 32242   | 9426      | 133   | 60     | 327       | 1      |
| Terra | legacy | search  | 14970   | 8291      | 118   | 78     | 330       | 0      |
| Terra | legacy | pages   | 14749   | 7384      | 114   | 63     | 362       | 0      |
| Terra | typed  | search  | 14990   | 6951      | 105   | 79     | 360       | 0      |
| Terra | typed  | pages   | 15162   | 7454      | 109   | 43     | 355       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 108904        | 730250            | 14/58          | 11          | 1094997        | 6           | 6           | 8              |
| typed  | search  | 108608        | 777868            | 22/60          | 17          | 1109702        | 7           | 6           | 0              |
| legacy | pages   | 111344        | 649083            | 28/54          | 10          | 997471         | 4           | 9           | 0              |
| typed  | pages   | 111640        | 604236            | 28/50          | 8           | 860060         | 7           | 5           | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 69           | 50       | 32     | 16/24             | 12          | 7           |
| typed  | search  | 77           | 45       | 30     | 14/25             | 17          | 10          |
| legacy | pages   | 64           | 55       | 30     | 22/25             | 15          | 4           |
| typed  | pages   | 58           | 45       | 16     | 14/15             | 9           | 3           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.286656   | $0.062886   | $0.139500 | 1175             | $0.000126     | $0.489168   |
| typed  | search  | $0.285133   | $0.056335   | $0.132240 | 1815             | $0.000194     | $0.473902   |
| legacy | pages   | $0.279754   | $0.058783   | $0.131548 | 593              | $0.000063     | $0.470148   |
| typed  | pages   | $0.249324   | $0.052686   | $0.133914 | 638              | $0.000067     | $0.435992   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
