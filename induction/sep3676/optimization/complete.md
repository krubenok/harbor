# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass   | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ------ | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 93/100 | 0.971      | $0.87317 | $0.00939 | 3489213 | 683767 | 180851    |
| Both  | typed  | search  | 92/100 | 0.965      | $0.84754 | $0.00921 | 3579710 | 671192 | 191614    |
| Haiku | legacy | search  | 47/50  | 0.984      | $0.12291 | $0.00262 | 1978568 | 368746 | 121473    |
| Haiku | typed  | search  | 47/50  | 0.981      | $0.13169 | $0.00280 | 2190671 | 378901 | 132447    |
| Terra | legacy | search  | 46/50  | 0.957      | $0.75026 | $0.01631 | 1510645 | 315021 | 59378     |
| Terra | typed  | search  | 45/50  | 0.949      | $0.71585 | $0.01591 | 1389039 | 292291 | 59167     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp       | Cheaper | Cost  | 95% cost %    | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | ------------ | ------- | ----- | ------------- | -------- | -------------- |
| legacy search | typed search | 1/2          | -1.0    | [-5.0, +2.0] | 48/100  | -2.9% | [-10.1, +4.4] | -1.9%    | [-10.1, +6.9]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input | Fresh | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ----- | ----- | --------- | ---------- | -------- | -------------- | ------------------ |
| legacy search | typed search | +2.6% | -1.8% | +6.0%     | -2.6%      | -4.6%    | -2.9%          | 91 (-3.8%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To           | Median cost change | Leave one out  | Pairs | Cost  | Pass before | Pass after |
| ------------- | ------------ | ------------------ | -------------- | ----- | ----- | ----------- | ---------- |
| legacy search | typed search | +0.6%              | [-4.5%, -0.9%] | 100   | -2.9% | 93          | 92         |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 147475  | 33376     | 510   | 154    | 4699      | 0      |
| Both  | typed  | search  | 151081  | 40533     | 519   | 157    | 5293      | 0      |
| Haiku | legacy | search  | 95850   | 25623     | 258   | 78     | 2121      | 0      |
| Haiku | typed  | search  | 100465  | 31982     | 269   | 82     | 2612      | 0      |
| Terra | legacy | search  | 51625   | 7753      | 252   | 76     | 2578      | 0      |
| Terra | typed  | search  | 50616   | 8551      | 250   | 75     | 2681      | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 306299        | 637812            | 26/130         | 10          | 1533039        | 7           | 3           | 0              |
| typed  | search  | 307779        | 660556            | 18/131         | 6           | 1499458        | 14          | 14          | 85             |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 140          | 106      | 34     | 24/39             | 14          | 6           |
| typed  | search  | 137          | 112      | 36     | 26/38             | 11          | 8           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.439665   | $0.075879   | $0.357627 | 5162             | $0.000549     | $0.873720   |
| typed  | search  | $0.412523   | $0.072955   | $0.362059 | 4546             | $0.000482     | $0.848019   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
