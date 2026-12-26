# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass | Mean score | API USD  | USD/pass | Input  | Fresh | Generated |
| ----- | ------ | ------- | ---- | ---------- | -------- | -------- | ------ | ----- | --------- |
| Both  | legacy | guide   | 4/10 | 0.540      | $0.11766 | $0.02942 | 597148 | 89303 | 20877     |
| Both  | legacy | both    | 4/10 | 0.590      | $0.11273 | $0.02818 | 432466 | 81531 | 21765     |
| Both  | typed  | guide   | 5/10 | 0.707      | $0.11288 | $0.02258 | 706955 | 88204 | 25714     |
| Both  | typed  | both    | 2/10 | 0.314      | $0.08153 | $0.04077 | 408751 | 56036 | 18765     |
| Haiku | legacy | guide   | 4/5  | 0.833      | $0.01529 | $0.00382 | 325065 | 46694 | 13344     |
| Haiku | legacy | both    | 3/5  | 0.767      | $0.01416 | $0.00472 | 274497 | 35859 | 14589     |
| Haiku | typed  | guide   | 4/5  | 0.833      | $0.01985 | $0.00496 | 485626 | 48446 | 18859     |
| Haiku | typed  | both    | 2/5  | 0.500      | $0.01232 | $0.00616 | 248941 | 29329 | 12927     |
| Terra | legacy | guide   | 0/5  | 0.248      | $0.10237 | —        | 272083 | 42609 | 7533      |
| Terra | legacy | both    | 1/5  | 0.414      | $0.09857 | $0.09857 | 157969 | 45672 | 7176      |
| Terra | typed  | guide   | 1/5  | 0.581      | $0.09303 | $0.09303 | 221329 | 39758 | 6855      |
| Terra | typed  | both    | 0/5  | 0.129      | $0.06921 | —        | 159810 | 26707 | 5838      |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From         | To          | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------ | ----------- | ------------ | ------- | -------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed guide  | typed both  | 0/3          | -30.0   | [-50.0, -10.0] | 8/10    | -27.8% | [-44.5, -3.3]  | +80.6%   | —              |
| legacy guide | typed both  | 0/2          | -20.0   | [-40.0, +0.0]  | 8/10    | -30.7% | [-48.0, -11.7] | +38.6%   | —              |
| legacy both  | typed both  | 0/2          | -20.0   | [-40.0, +0.0]  | 7/10    | -27.7% | [-52.5, +12.7] | +44.7%   | —              |
| legacy guide | legacy both | 1/1          | +0.0    | [-30.0, +30.0] | 4/10    | -4.2%  | [-20.8, +13.4] | -4.2%    | —              |
| legacy guide | typed guide | 1/0          | +10.0   | [+0.0, +30.0]  | 4/10    | -4.1%  | [-13.8, +4.9]  | -23.3%   | —              |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From         | To          | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------ | ----------- | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed guide  | typed both  | -42.2% | -36.5% | -27.0%    | -27.1%     | -29.7%   | -27.8%         | 2 (-4.4%)          |
| legacy guide | typed both  | -31.5% | -37.3% | -10.1%    | -30.0%     | -36.8%   | -30.7%         | 2 (+23.5%)         |
| legacy both  | typed both  | -5.5%  | -31.3% | -13.8%    | -26.2%     | -3.6%    | -27.7%         | 2 (+32.8%)         |
| legacy guide | legacy both | -27.6% | -8.7%  | +4.3%     | -5.1%      | -34.5%   | -4.1%          | 3 (-0.0%)          |
| legacy guide | typed guide | +18.4% | -1.2%  | +23.2%    | -3.9%      | -10.1%   | -4.0%          | 4 (+18.2%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From         | To         | Median cost change | Leave one out    | Pairs | Cost   | Pass before | Pass after |
| ------------ | ---------- | ------------------ | ---------------- | ----- | ------ | ----------- | ---------- |
| typed guide  | typed both | -38.6%             | [-38.1%, -22.1%] | 9     | -24.8% | 5           | 2          |
| legacy guide | typed both | -36.9%             | [-38.4%, -23.5%] | 9     | -29.5% | 4           | 2          |
| legacy both  | typed both | -39.1%             | [-40.4%, -16.7%] | 9     | -26.0% | 4           | 2          |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | guide   | 15146   | 5731      | 70    | 32     | 312       | 0      |
| Both  | legacy | both    | 15278   | 6487      | 56    | 1      | 306       | 0      |
| Both  | typed  | guide   | 18349   | 7365      | 82    | 51     | 287       | 0      |
| Both  | typed  | both    | 13036   | 5729      | 52    | 2      | 270       | 1      |
| Haiku | legacy | guide   | 10004   | 3340      | 35    | 10     | 157       | 0      |
| Haiku | legacy | both    | 10634   | 3955      | 31    | 0      | 145       | 0      |
| Haiku | typed  | guide   | 13938   | 4921      | 51    | 35     | 144       | 0      |
| Haiku | typed  | both    | 9184    | 3743      | 28    | 1      | 97        | 1      |
| Terra | legacy | guide   | 5142    | 2391      | 35    | 22     | 155       | 0      |
| Terra | legacy | both    | 4644    | 2532      | 25    | 1      | 161       | 0      |
| Terra | typed  | guide   | 4411    | 2444      | 31    | 16     | 143       | 0      |
| Terra | typed  | both    | 3852    | 1986      | 24    | 1      | 173       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | guide   | 30661         | 109481            | 16/16          | 2           | 178791         | 2           | 6           | 0              |
| typed  | guide   | 30957         | 105937            | 18/18          | 4           | 171670         | 5           | 6           | 0              |
| legacy | both    | 50964         | 3608              | 1/1            | 0           | 75218          | 2           | 7           | 0              |
| typed  | both    | 50668         | 189               | 1/1            | 1           | 81825          | 7           | 6           | 12             |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | guide   | 18           | 1        | 1      | 0/6               | 2           | 0           |
| typed  | guide   | 22           | 0        | 0      | 0/7               | 1           | 0           |
| legacy | both    | 1            | 0        | 0      | —                 | 0           | 0           |
| typed  | both    | 2            | 1        | 0      | —                 | 0           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | guide   | $0.059070   | $0.014257   | $0.044337 | 0                | $0.000000     | $0.117664   |
| typed  | guide   | $0.055727   | $0.013450   | $0.043705 | 653              | $0.000069     | $0.112951   |
| legacy | both    | $0.061552   | $0.008001   | $0.043174 | 1307             | $0.000138     | $0.112866   |
| typed  | both    | $0.037030   | $0.008851   | $0.035653 | 603              | $0.000064     | $0.081599   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
