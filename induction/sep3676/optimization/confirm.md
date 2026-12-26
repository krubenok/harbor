# Full Code Mode results

[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)

Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.

| Model | SDK    | Catalog | Pass  | Mean score | API USD  | USD/pass | Input   | Fresh  | Generated |
| ----- | ------ | ------- | ----- | ---------- | -------- | -------- | ------- | ------ | --------- |
| Both  | legacy | search  | 14/36 | 0.641      | $0.54134 | $0.03867 | 2995772 | 453209 | 69514     |
| Both  | legacy | guide   | 16/36 | 0.650      | $0.38263 | $0.02391 | 2171173 | 310833 | 66234     |
| Both  | typed  | search  | 19/36 | 0.740      | $0.50018 | $0.02633 | 2724606 | 419874 | 70270     |
| Both  | typed  | guide   | 16/36 | 0.619      | $0.37452 | $0.02341 | 2163506 | 301773 | 63802     |
| Haiku | legacy | search  | 8/18  | 0.672      | $0.06329 | $0.00791 | 1612417 | 213613 | 45223     |
| Haiku | legacy | guide   | 11/18 | 0.773      | $0.05403 | $0.00491 | 1288222 | 162387 | 44952     |
| Haiku | typed  | search  | 11/18 | 0.792      | $0.06156 | $0.00560 | 1461946 | 202794 | 47256     |
| Haiku | typed  | guide   | 10/18 | 0.648      | $0.05220 | $0.00522 | 1263466 | 159402 | 42491     |
| Terra | legacy | search  | 6/18  | 0.610      | $0.47805 | $0.07967 | 1383355 | 239596 | 24291     |
| Terra | legacy | guide   | 5/18  | 0.528      | $0.32861 | $0.06572 | 882951  | 148446 | 21282     |
| Terra | typed  | search  | 8/18  | 0.687      | $0.43861 | $0.05483 | 1262660 | 217080 | 23014     |
| Terra | typed  | guide   | 6/18  | 0.590      | $0.32231 | $0.05372 | 900040  | 142371 | 21311     |

## Paired changes

Gains and losses count changed grades. Pass differences use percentage points. Intervals resample tasks with both models together. The cost per pass interval is omitted if any draw has no passes in either condition.

| From          | To           | Gains/losses | Pass pp | 95% pp         | Cheaper | Cost   | 95% cost %     | USD/pass | 95% USD/pass % |
| ------------- | ------------ | ------------ | ------- | -------------- | ------- | ------ | -------------- | -------- | -------------- |
| typed search  | typed guide  | 2/5          | -8.3    | [-22.3, +5.6]  | 28/36   | -25.1% | [-34.0, -16.8] | -11.1%   | [-34.0, +28.7] |
| legacy search | typed guide  | 3/1          | +5.6    | [-5.6, +16.7]  | 29/36   | -30.8% | [-38.5, -23.5] | -39.5%   | [-57.6, -25.3] |
| legacy guide  | typed guide  | 2/2          | +0.0    | [-11.1, +11.1] | 19/36   | -2.1%  | [-9.8, +7.1]   | -2.1%    | [-29.0, +33.1] |
| legacy search | legacy guide | 4/2          | +5.6    | [-8.3, +19.4]  | 34/36   | -29.3% | [-35.9, -22.6] | -38.2%   | [-60.7, -13.9] |
| legacy search | typed search | 6/1          | +13.9   | [+0.0, +30.6]  | 21/36   | -7.6%  | [-16.4, +0.4]  | -31.9%   | [-60.0, -3.0]  |

## Token changes and pricing assumptions

Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate. The last column counts pairs where both passed and shows their cost change.

| From          | To           | Input  | Fresh  | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| ------------- | ------------ | ------ | ------ | --------- | ---------- | -------- | -------------- | ------------------ |
| typed search  | typed guide  | -20.6% | -28.1% | -9.2%     | -24.0%     | -25.4%   | -25.1%         | 14 (-18.7%)        |
| legacy search | typed guide  | -27.8% | -33.4% | -8.2%     | -29.6%     | -31.7%   | -30.8%         | 13 (-17.4%)        |
| legacy guide  | typed guide  | -0.4%  | -2.9%  | -3.7%     | -1.9%      | +1.2%    | -2.1%          | 14 (+7.4%)         |
| legacy search | legacy guide | -27.5% | -31.4% | -4.7%     | -28.3%     | -32.5%   | -29.3%         | 12 (-23.3%)        |
| legacy search | typed search | -9.1%  | -7.4%  | +1.1%     | -7.4%      | -8.4%    | -7.6%          | 13 (+1.9%)         |

## Sensitivity to task mix and early stops

The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.

| From          | To          | Median cost change | Leave one out    | Pairs | Cost   | Pass before | Pass after |
| ------------- | ----------- | ------------------ | ---------------- | ----- | ------ | ----------- | ---------- |
| typed search  | typed guide | -18.8%             | [-27.1%, -20.9%] | 35    | -24.8% | 18          | 16         |
| legacy search | typed guide | -27.2%             | [-32.6%, -27.8%] | 35    | -30.8% | 14          | 16         |
| legacy guide  | typed guide | -0.8%              | [-4.3%, -0.0%]   | 35    | -2.1%  | 16          | 16         |

## Model output and tool use

| Model | SDK    | Catalog | Visible | Reasoning | Steps | Search | MCP calls | No MCP |
| ----- | ------ | ------- | ------- | --------- | ----- | ------ | --------- | ------ |
| Both  | legacy | search  | 49509   | 20005     | 258   | 134    | 699       | 1      |
| Both  | legacy | guide   | 48297   | 17937     | 244   | 111    | 646       | 1      |
| Both  | typed  | search  | 50429   | 19841     | 245   | 109    | 715       | 0      |
| Both  | typed  | guide   | 47197   | 16605     | 247   | 127    | 601       | 1      |
| Haiku | legacy | search  | 33458   | 11765     | 139   | 49     | 318       | 1      |
| Haiku | legacy | guide   | 33212   | 11740     | 131   | 32     | 304       | 1      |
| Haiku | typed  | search  | 34352   | 12904     | 132   | 37     | 334       | 0      |
| Haiku | typed  | guide   | 31889   | 10602     | 130   | 46     | 271       | 1      |
| Terra | legacy | search  | 16051   | 8240      | 119   | 85     | 381       | 0      |
| Terra | legacy | guide   | 15085   | 6197      | 113   | 79     | 342       | 0      |
| Terra | typed  | search  | 16077   | 6937      | 113   | 72     | 381       | 0      |
| Terra | typed  | guide   | 15308   | 6003      | 117   | 81     | 330       | 0      |

## Discovery and execution

Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.

| SDK    | Catalog | Initial input | Search-only chars | Use .signature | Mixed cells | All cell chars | Cell errors | Tool errors | Invalid inputs |
| ------ | ------- | ------------- | ----------------- | -------------- | ----------- | -------------- | ----------- | ----------- | -------------- |
| legacy | search  | 109200        | 858338            | 16/61          | 16          | 1233392        | 7           | 1           | 0              |
| typed  | search  | 109200        | 781168            | 20/49          | 11          | 1154876        | 5           | 7           | 0              |
| legacy | guide   | 111592        | 417057            | 48/48          | 14          | 669015         | 7           | 1           | 0              |
| typed  | guide   | 111296        | 409268            | 49/50          | 15          | 669496         | 7           | 2           | 0              |

## Pagination

A search cell can make several calls. We count cells printing a JSON `next` key, cells printing `next` with an offset, and cells where the latter was visible among those with an unfiltered gateway search and more tools available. The last two columns count cells using a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.

| SDK    | Catalog | Search cells | Next key | Cursor | Visible when more | Used offset | Description |
| ------ | ------- | ------------ | -------- | ------ | ----------------- | ----------- | ----------- |
| legacy | search  | 77           | 50       | 36     | 16/25             | 16          | 7           |
| typed  | search  | 60           | 39       | 18     | 8/13              | 7           | 9           |
| legacy | guide   | 62           | 2        | 1      | 1/12              | 1           | 0           |
| typed  | guide   | 65           | 1        | 1      | 0/9               | 1           | 0           |

## Estimated cost breakdown

Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.

| SDK    | Catalog | Fresh input | Cache reads | Generated | Auxiliary tokens | Auxiliary USD | Session USD |
| ------ | ------- | ----------- | ----------- | --------- | ---------------- | ------------- | ----------- |
| legacy | search  | $0.326100   | $0.071176   | $0.144066 | 3060             | $0.000329     | $0.541671   |
| typed  | search  | $0.296607   | $0.064871   | $0.138698 | 3709             | $0.000398     | $0.500574   |
| legacy | guide   | $0.205764   | $0.047984   | $0.128886 | 2431             | $0.000262     | $0.382895   |
| typed  | guide   | $0.197794   | $0.048924   | $0.127801 | 3063             | $0.000329     | $0.374848   |

See [the comparison key](README.md#reading-the-tables) for the display settings.
