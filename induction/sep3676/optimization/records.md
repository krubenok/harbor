# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 43/58 | 0.859      | $0.60947 | $0.01417 | 3055185 | 492115 | 96805     |
| Both  | legacy | items   | 41/58 | 0.837      | $0.59989 | $0.01463 | 2903499 | 471580 | 96658     |
| Both  | typed  | search  | 41/58 | 0.854      | $0.59783 | $0.01458 | 3037845 | 487860 | 98364     |
| Both  | typed  | items   | 39/58 | 0.829      | $0.55996 | $0.01436 | 2641793 | 449913 | 91506     |
| Haiku | legacy | search  | 25/29 | 0.936      | $0.07685 | $0.00307 | 1720859 | 240598 | 63966     |
| Haiku | legacy | items   | 24/29 | 0.928      | $0.07379 | $0.00307 | 1615578 | 219053 | 64899     |
| Haiku | typed  | search  | 23/29 | 0.910      | $0.07847 | $0.00341 | 1744894 | 241873 | 66435     |
| Haiku | typed  | items   | 22/29 | 0.887      | $0.07018 | $0.00319 | 1466121 | 220507 | 60342     |
| Terra | legacy | search  | 18/29 | 0.781      | $0.53262 | $0.02959 | 1334326 | 251517 | 32839     |
| Terra | legacy | items   | 17/29 | 0.745      | $0.52611 | $0.03095 | 1287921 | 252527 | 31759     |
| Terra | typed  | search  | 18/29 | 0.798      | $0.51936 | $0.02885 | 1292951 | 245987 | 31929     |
| Terra | typed  | items   | 17/29 | 0.772      | $0.48978 | $0.02881 | 1175672 | 229406 | 31164     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp        | Cheaper | Cost  | 95% cost %    | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | ------------- | ------- | ----- | ------------- | -------- | -------------- |
| typed search  | typed items  | 1/3          | -3.4    | [-10.3, +3.4] | 36/58   | -6.3% | [-13.9, +1.8] | -1.5%    | [-12.3, +13.0] |
| legacy search | typed items  | 0/4          | -6.9    | [-13.8, -1.7] | 40/58   | -8.1% | [-13.3, -2.8] | +1.3%    | [-7.9, +14.4]  |
| legacy items  | typed items  | 1/3          | -3.4    | [-10.3, +3.4] | 35/58   | -6.7% | [-13.5, -0.2] | -1.9%    | [-12.2, +12.0] |
| legacy search | legacy items | 1/3          | -3.4    | [-10.3, +3.4] | 30/58   | -1.6% | [-6.1, +4.1]  | +3.2%    | [-6.9, +15.5]  |
| legacy search | typed search | 1/3          | -3.4    | [-10.3, +3.4] | 34/58   | -1.9% | [-9.1, +6.6]  | +2.9%    | [-6.4, +14.7]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ----- | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed items  | -13.0% | -7.8% | -7.0%     | -6.3%      | -9.2%    | -6.3%          | 38 (-12.7%)        |
| legacy search | typed items  | -13.5% | -8.6% | -5.5%     | -8.0%      | -11.4%   | -8.1%          | 39 (-6.9%)         |
| legacy items  | typed items  | -9.0%  | -4.6% | -5.3%     | -6.4%      | -8.1%    | -6.7%          | 38 (-9.4%)         |
| legacy search | legacy items | -5.0%  | -4.2% | -0.2%     | -1.7%      | -3.6%    | -1.6%          | 40 (+0.7%)         |
| legacy search | typed search | -0.6%  | -0.9% | +1.6%     | -1.9%      | -2.5%    | -1.9%          | 40 (+5.9%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out  | Pairs | Cost  | Pass before | Pass after |
| ------------- | ----------- | ------------------ | -------------- | ----- | ----- | ----------- | ---------- |
| typed search  | typed items | -5.1%              | [-8.8%, -4.5%] | 58    | -6.3% | 41          | 39         |
| legacy search | typed items | -6.9%              | [-9.1%, -6.7%] | 58    | -8.1% | 43          | 39         |
| legacy items  | typed items | -6.3%              | [-8.2%, -5.2%] | 58    | -6.7% | 41          | 39         |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 75193   | 21612     | 334   | 155    | 2847      | 0      |
| Both  | legacy | items   | 74208   | 22450     | 333   | 150    | 1308      | 0      |
| Both  | typed  | search  | 77283   | 21081     | 344   | 189    | 2076      | 0      |
| Both  | typed  | items   | 72719   | 18787     | 309   | 146    | 1405      | 0      |
| Haiku | legacy | search  | 51150   | 12816     | 179   | 55     | 1539      | 0      |
| Haiku | legacy | items   | 50697   | 14202     | 180   | 65     | 966       | 0      |
| Haiku | typed  | search  | 53120   | 13315     | 187   | 86     | 1044      | 0      |
| Haiku | typed  | items   | 48679   | 11663     | 161   | 61     | 1034      | 0      |
| Terra | legacy | search  | 24043   | 8796      | 155   | 100    | 1308      | 0      |
| Terra | legacy | items   | 23511   | 8248      | 153   | 85     | 342       | 0      |
| Terra | typed  | search  | 24163   | 7766      | 157   | 103    | 1032      | 0      |
| Terra | typed  | items   | 24040   | 7124      | 148   | 85     | 371       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 176131        | 794235            | 21/69          | 21          | 1272139        | 7           | 2           | 16             |
| typed  | search  | 175243        | 750426            | 24/75          | 17          | 1252314        | 8           | 1           | 115            |
| legacy | items   | 174947        | 739629            | 26/72          | 16          | 1224396        | 3           | 1           | 16             |
| typed  | items   | 175835        | 767121            | 22/68          | 20          | 1174581        | 4           | 1           | 4              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 90           | 55       | 34     | 13/28             | 10          | 10          |
| typed  | search  | 92           | 57       | 35     | 16/35             | 14          | 6           |
| legacy | items   | 88           | 54       | 33     | 12/29             | 12          | 11          |
| typed  | items   | 88           | 53       | 30     | 12/30             | 11          | 11          |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.344344   | $0.068943   | $0.196178 | 2460             | $0.000264     | $0.609729   |
| typed  | search  | $0.337589   | $0.067378   | $0.192862 | 2537             | $0.000269     | $0.598099   |
| legacy | items   | $0.342915   | $0.065735   | $0.191245 | 3139             | $0.000333     | $0.600228   |
| typed  | items   | $0.314200   | $0.059769   | $0.185991 | 3077             | $0.000326     | $0.560287   |

## Item declarations and detail calls

Only the server declaration changes. Each record count is the number of returned items across successful calls to the six affected methods. The call columns include failed attempts. Search includes every ordinary control. Printed type counts sessions that displayed at least one complete affected signature from the assigned catalog in a search cell. It can miss a partial or reformatted signature. Every assigned session enters the estimates.

| SDK    | Catalog | Printed type | Used lists | List calls | Items | Used details | Detail calls | Completed | Matched | MCP calls | Errors |
| ------ | ------- | ------------ | ---------- | ---------- | ----- | ------------ | ------------ | --------- | ------- | --------- | ------ |
| legacy | search  | 55           | 33         | 160        | 2195  | 17           | 2240         | 2240      | 2       | 2847      | 2      |
| typed  | search  | 56           | 40         | 318        | 5897  | 13           | 1327         | 1327      | 8       | 2076      | 1      |
| legacy | items   | 50           | 39         | 259        | 4762  | 9            | 632          | 632       | 9       | 1308      | 1      |
| typed  | items   | 55           | 45         | 375        | 7805  | 8            | 609          | 609       | 596     | 1405      | 1      |

Completed counts successful detail lookups. Matched counts those with an entire result identical to an item the same service had listed earlier in simulator order. This secondary check measures repeated data. Calls can overlap, and an agent may have good reason to verify that a record is still current.

## Results by advertised service

This secondary breakdown uses the services in each catalog, regardless of whether the model called them. Each arrow runs from ordinary to more specific item declarations with the protocol held fixed. Fewer/more counts pairs that used fewer or more detail calls with specific item types. A single loop can account for hundreds of calls. Each task contributes one pair per model.

| Services | SDK    | Pairs | Pass    | List calls | Detail calls | MCP calls   | Fewer/more | Cost   | USD/pass |
| -------- | ------ | ----- | ------- | ---------- | ------------ | ----------- | ---------- | ------ | -------- |
| Calendar | legacy | 20    | 9 → 9   | 16 → 16    | 3 → 1        | 188 → 178   | 2/0        | -0.0%  | -0.0%    |
| Calendar | typed  | 20    | 9 → 8   | 15 → 12    | 3 → 7        | 181 → 174   | 0/1        | -1.3%  | +11.1%   |
| Tracks   | legacy | 28    | 28 → 27 | 128 → 228  | 2236 → 621   | 2454 → 938  | 9/1        | +2.4%  | +6.1%    |
| Tracks   | typed  | 28    | 27 → 26 | 282 → 346  | 1323 → 601   | 1695 → 1032 | 7/1        | -16.1% | -12.9%   |
| Both     | legacy | 10    | 6 → 5   | 16 → 15    | 1 → 10       | 205 → 192   | 0/2        | -7.8%  | +10.6%   |
| Both     | typed  | 10    | 5 → 5   | 21 → 17    | 1 → 1        | 200 → 199   | 0/0        | +1.0%  | +1.0%    |

See [the comparison key](README.md#reading-the-tables) for the display settings.
