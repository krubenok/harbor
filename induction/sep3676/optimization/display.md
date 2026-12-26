# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK   | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ----- | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | typed | guide   | 15/36 | 0.632      | $0.36574 | $0.02438 | 2078170 | 282387 | 64230     |
| Both  | typed | rows    | 16/36 | 0.631      | $0.38582 | $0.02411 | 2198158 | 293470 | 69395     |
| Haiku | typed | guide   | 9/18  | 0.662      | $0.05007 | $0.00556 | 1193049 | 141464 | 43750     |
| Haiku | typed | rows    | 9/18  | 0.657      | $0.05317 | $0.00591 | 1260423 | 150353 | 46573     |
| Terra | typed | guide   | 6/18  | 0.602      | $0.31568 | $0.05261 | 885121  | 140923 | 20480     |
| Terra | typed | rows    | 7/18  | 0.605      | $0.33265 | $0.04752 | 937735  | 143117 | 22822     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From        | To         | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost  | 95% cost %    | USD/pass | 95% USD/pass % |
| ----------- | ---------- | ------------ | ------- | -------------- | ------- | ----- | ------------- | -------- | -------------- |
| typed guide | typed rows | 4/3          | +2.8    | [-11.1, +16.7] | 18/36   | +5.5% | [-5.9, +21.0] | -1.1%    | [-30.1, +43.6] |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From        | To         | Input | Fresh | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ----------- | ---------- | ----- | ----- | --------- | ---------- | -------- | -------------- | ------------------ |
| typed guide | typed rows | +5.8% | +3.9% | +8.0%     | +5.9%      | +6.4%    | +5.5%          | 12 (+0.5%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From        | To         | Median cost change | Leave one out  | Pairs | Cost  | Pass before | Pass after |
| ----------- | ---------- | ------------------ | -------------- | ----- | ----- | ----------- | ---------- |
| typed guide | typed rows | -0.1%              | [-0.0%, +7.7%] | 35    | +5.5% | 15          | 16         |

## Model output and tool use

| Model | SDK   | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ----- | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | typed | guide   | 47755   | 16475     | 249   | 130    | 665       | 1      |
| Both  | typed | rows    | 50449   | 18946     | 257   | 145    | 696       | 1      |
| Haiku | typed | guide   | 32864   | 10886     | 132   | 49     | 310       | 1      |
| Haiku | typed | rows    | 34630   | 11943     | 136   | 63     | 331       | 1      |
| Terra | typed | guide   | 14891   | 5589      | 117   | 81     | 355       | 0      |
| Terra | typed | rows    | 15819   | 7003      | 121   | 82     | 365       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK   | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ----- | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| typed | guide   | 111296        | 421635            | 54/55          | 11          | 652716         | 6           | 9           | 0              |
| typed | rows    | 110704        | 409050            | 51/54          | 14          | 649578         | 8           | 20          | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK   | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ----- | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| typed | guide   | 66           | 0        | 0      | 0/13              | 2           | 0           |
| typed | rows    | 68           | 1        | 0      | 0/16              | 4           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK   | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ----- | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| typed | guide   | $0.193742   | $0.047726   | $0.124275 | 3012             | $0.000320     | $0.366062   |
| typed | rows    | $0.197592   | $0.050832   | $0.137397 | 1839             | $0.000197     | $0.386017   |

## Compact displays

The renderer changed 36 displays across 17/36 sessions with the option enabled. The main comparison includes them all.

Of 7 changed grades, 6 occurred in pairs where the treatment never rendered a table. This breakdown uses outcomes observed after assignment.

The [display replay](rows.mjs) recovered 50 complete arrays containing 625 records and reproduced every compact display from matching SDK calls. The same emitted values used 122,704 bytes as ordinary JSON and 85,926 bytes with the table legend (-30.0%). These sizes describe only the affected displays. The measured model costs above cover the complete sessions.
