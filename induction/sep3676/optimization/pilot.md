# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass | Mean score | API USD  | USD/pass | Input  | Fresh  | Generated |
| ----- | ------ | ------- | ---- | ---------- | -------- | -------- | ------ | ------ | --------- |
| Both  | legacy | search  | 4/10 | 0.507      | $0.14113 | $0.03528 | 874991 | 121927 | 22504     |
| Both  | legacy | stubs   | 3/10 | 0.524      | $0.11001 | $0.03667 | 427759 | 89596  | 22025     |
| Both  | typed  | search  | 4/10 | 0.540      | $0.15731 | $0.03933 | 950957 | 131228 | 25994     |
| Both  | typed  | stubs   | 2/10 | 0.340      | $0.10338 | $0.05169 | 431960 | 61590  | 16871     |
| Haiku | legacy | search  | 4/5  | 0.800      | $0.02051 | $0.00513 | 525756 | 61382  | 16399     |
| Haiku | legacy | stubs   | 2/5  | 0.600      | $0.01568 | $0.00784 | 285894 | 43395  | 15663     |
| Haiku | typed  | search  | 4/5  | 0.833      | $0.02281 | $0.00570 | 616813 | 62860  | 18841     |
| Haiku | typed  | stubs   | 2/5  | 0.467      | $0.00951 | $0.00476 | 203891 | 20564  | 10219     |
| Terra | legacy | search  | 0/5  | 0.214      | $0.12062 | —        | 349235 | 60545  | 6105      |
| Terra | legacy | stubs   | 1/5  | 0.448      | $0.09433 | $0.09433 | 141865 | 46201  | 6362      |
| Terra | typed  | search  | 0/5  | 0.248      | $0.13449 | —        | 334144 | 68368  | 7153      |
| Terra | typed  | stubs   | 0/5  | 0.214      | $0.09387 | —        | 228069 | 41026  | 6652      |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | -------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed search  | typed stubs  | 0/2          | -20.0   | [-40.0, +0.0]  | 9/10    | -34.3% | [-44.6, -13.6] | +31.4%   | —              |
| legacy search | typed stubs  | 0/2          | -20.0   | [-40.0, +0.0]  | 9/10    | -26.7% | [-42.8, -6.9]  | +46.5%   | —              |
| legacy stubs  | typed stubs  | 0/1          | -10.0   | [-30.0, +0.0]  | 6/10    | -6.0%  | [-34.4, +54.2] | +41.0%   | —              |
| legacy search | legacy stubs | 1/2          | -10.0   | [-40.0, +20.0] | 8/10    | -22.1% | [-42.7, -8.3]  | +3.9%    | —              |
| legacy search | typed search | 0/0          | +0.0    | [+0.0, +0.0]   | 4/10    | +11.5% | [-3.5, +17.9]  | +11.5%   | —              |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed stubs  | -54.6% | -53.1% | -35.1%    | -33.2%     | -35.0%   | -34.2%         | 2 (-31.6%)         |
| legacy search | typed stubs  | -50.6% | -49.5% | -25.0%    | -25.6%     | -34.9%   | -26.6%         | 2 (-27.2%)         |
| legacy stubs  | typed stubs  | +1.0%  | -31.3% | -23.4%    | -4.9%      | +36.5%   | -6.0%          | 2 (-24.8%)         |
| legacy search | legacy stubs | -51.1% | -26.5% | -2.1%     | -21.8%     | -52.3%   | -22.0%         | 2 (-3.2%)          |
| legacy search | typed search | +8.7%  | +7.6%  | +15.5%    | +11.4%     | +0.1%    | +11.5%         | 4 (+0.1%)          |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out    | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | ---------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed stubs | -37.4%             | [-40.4%, -30.8%] | 9     | -31.4% | 4           | 2          |
| legacy search | typed stubs | -31.2%             | [-32.7%, -21.3%] | 9     | -24.4% | 4           | 2          |
| legacy stubs  | typed stubs | -20.6%             | [-17.1%, +6.9%]  | 9     | -2.1%  | 3           | 2          |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 16397   | 6107      | 78    | 37     | 287       | 0      |
| Both  | legacy | stubs   | 16289   | 5736      | 53    | 2      | 311       | 0      |
| Both  | typed  | search  | 18417   | 7577      | 78    | 51     | 332       | 0      |
| Both  | typed  | stubs   | 11829   | 5042      | 53    | 5      | 248       | 1      |
| Haiku | legacy | search  | 12525   | 3874      | 47    | 16     | 166       | 0      |
| Haiku | legacy | stubs   | 11889   | 3774      | 31    | 0      | 168       | 0      |
| Haiku | typed  | search  | 13739   | 5102      | 49    | 31     | 189       | 0      |
| Haiku | typed  | stubs   | 7465    | 2754      | 24    | 0      | 83        | 1      |
| Terra | legacy | search  | 3872    | 2233      | 31    | 21     | 121       | 0      |
| Terra | legacy | stubs   | 4400    | 1962      | 22    | 2      | 143       | 0      |
| Terra | typed  | search  | 4678    | 2475      | 29    | 20     | 143       | 0      |
| Terra | typed  | stubs   | 4364    | 2288      | 29    | 5      | 165       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 30753         | 179214            | 7/17           | 9           | 307490         | 3           | 19          | 1              |
| typed  | search  | 30753         | 199637            | 6/20           | 1           | 325274         | 0           | 7           | 0              |
| legacy | stubs   | 50760         | 0                 | 0/0            | 2           | 78227          | 3           | 1           | 0              |
| typed  | stubs   | 50760         | 17808             | 0/2            | 3           | 107122         | 5           | 7           | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 26           | 14       | 6      | 3/7               | 3           | 3           |
| typed  | search  | 21           | 14       | 9      | 5/9               | 6           | 3           |
| legacy | stubs   | 2            | 2        | 1      | —                 | 0           | 0           |
| typed  | stubs   | 5            | 5        | 2      | —                 | 0           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.083328   | $0.019078   | $0.038725 | 653              | $0.000069     | $0.141200   |
| typed  | search  | $0.093293   | $0.018828   | $0.045186 | 1273             | $0.000134     | $0.157441   |
| legacy | stubs   | $0.063157   | $0.007208   | $0.039642 | 1855             | $0.000198     | $0.110205   |
| typed  | stubs   | $0.053830   | $0.011185   | $0.038370 | 2408             | $0.000257     | $0.103642   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
