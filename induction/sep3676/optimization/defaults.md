# Original Code Mode instructions on the PTC-Bench main split

[Selection rule](plan.md#default-behavior-on-the-entire-main-split) · [Rates](README.md#api-pricing) · [Reproduction](reproduction.md)

The 400 sessions below use both models on 100 tasks with the same [task suffix](../sdk-ptc/trial.py). No extra discovery instruction, pinned signatures or row rendering. Each pair uses the first original-prompt runs on the released SDK and the draft. The input files are [pilot](pilot.csv), [confirm](confirm.csv), [transfer](transfer.csv), [fresh](fresh.csv), [complete](complete.csv). The [last 50 tasks](complete.md) were assigned after the prompt experiments. The full-split comparison is exploratory. Failed attempts contribute to cost.

| Model | SDK    | Catalog | Pass    | Mean score | API USD  | USD/pass | Input   | Fresh   | Generated |
| ----- | ------ | ------- | ------- | ---------- | -------- | -------- | ------- | ------- | --------- |
| Both  | legacy | search  | 154/200 | 0.862      | $2.01832 | $0.01311 | 9340198 | 1593268 | 357919    |
| Both  | typed  | search  | 158/200 | 0.887      | $1.97512 | $0.01250 | 9331892 | 1584321 | 377005    |
| Haiku | legacy | search  | 80/100  | 0.881      | $0.26330 | $0.00329 | 5228382 | 822956  | 232826    |
| Haiku | typed  | search  | 84/100  | 0.921      | $0.27836 | $0.00331 | 5408175 | 841537  | 255080    |
| Terra | legacy | search  | 74/100  | 0.842      | $1.75502 | $0.02372 | 4111816 | 770312  | 125093    |
| Terra | typed  | search  | 74/100  | 0.852      | $1.69675 | $0.02293 | 3923717 | 742784  | 121925    |

## Paired changes from released to draft

Each row is a separate view of the sample. Gains and losses count grade changes. The 95% intervals resample tasks 10,000 times, keeping both models together wherever present. They describe task mix and omit variation from running the same model again.

Repeat controls substitute [the second runs](paging.csv) on 18 multi-API tasks for the first runs on those tasks. No exceptions drops entire tasks with [trace exceptions](reproduction.md#background-jobs) in these original-prompt sessions. The affected tasks are `ptc_grocery_gift_card_0`, `ptc_grocery_set_cover_0`.

| Panel           | Pairs | Legacy pass | Draft pass | Legacy USD | Draft USD |
| --------------- | ----- | ----------- | ---------- | ---------- | --------- |
| All             | 200   | 154         | 158        | $2.01832   | $1.97512  |
| Haiku           | 100   | 80          | 84         | $0.26330   | $0.27836  |
| Terra           | 100   | 74          | 74         | $1.75502   | $1.69675  |
| Multi-API       | 46    | 18          | 23         | $0.68247   | $0.65748  |
| Single-API      | 154   | 136         | 135        | $1.33585   | $1.31764  |
| Last 50         | 100   | 93          | 92         | $0.87317   | $0.84754  |
| Repeat controls | 200   | 155         | 159        | $1.96602   | $1.94865  |
| No exceptions   | 196   | 152         | 154        | $1.91815   | $1.87599  |

| Panel           | Gains/losses | Pass pp | 95% pp        | Cheaper | Cost  | 95% cost %    | USD/pass | 95% USD/pass % |
| --------------- | ------------ | ------- | ------------- | ------- | ----- | ------------- | -------- | -------------- |
| All             | 9/5          | +2.0    | [-1.5, +6.0]  | 99/200  | -2.1% | [-6.5, +2.2]  | -4.6%    | [-11.7, +2.4]  |
| Haiku           | 7/3          | +4.0    | [-2.0, +10.0] | 42/100  | +5.7% | [-1.4, +13.8] | +0.7%    | [-10.0, +12.9] |
| Terra           | 2/2          | +0.0    | [-4.0, +4.0]  | 57/100  | -3.3% | [-8.2, +1.5]  | -3.3%    | [-11.2, +4.7]  |
| Multi-API       | 6/1          | +10.9   | [+0.0, +23.9] | 25/46   | -3.7% | [-11.9, +4.0] | -24.6%   | [-48.5, +0.0]  |
| Single-API      | 3/4          | -0.6    | [-3.9, +2.6]  | 74/154  | -1.4% | [-6.4, +3.7]  | -0.6%    | [-7.0, +6.5]   |
| Last 50         | 1/2          | -1.0    | [-5.0, +2.0]  | 48/100  | -2.9% | [-10.1, +4.4] | -1.9%    | [-10.1, +6.9]  |
| Repeat controls | 9/5          | +2.0    | [-2.0, +6.5]  | 100/200 | -0.9% | [-5.2, +3.4]  | -3.4%    | [-9.7, +3.3]   |
| No exceptions   | 7/5          | +1.0    | [-2.6, +4.6]  | 97/196  | -2.2% | [-6.7, +2.4]  | -3.5%    | [-10.7, +3.9]  |

## Tokens and cost sensitivity

Total tokens include cache reads, visible output and reasoning. Fresh input includes cache writes and excludes reads. Generated combines visible and reasoning tokens. Tokens/pass divides all tokens, including failed attempts, by passes. Costs reflect the observed model mix in each row.

| Panel           | Legacy tokens | Draft tokens | Tokens | Tokens/pass | Fresh USD | Read USD | Generated USD |
| --------------- | ------------- | ------------ | ------ | ----------- | --------- | -------- | ------------- |
| All             | 9698117       | 9708897      | +0.1%  | -2.4%       | -3.0%     | -3.0%    | -0.6%         |
| Haiku           | 5461208       | 5663255      | +3.7%  | -1.2%       | +2.3%     | +3.7%    | +9.6%         |
| Terra           | 4236909       | 4045642      | -4.5%  | -4.5%       | -3.6%     | -4.8%    | -2.5%         |
| Multi-API       | 3962781       | 3771827      | -4.8%  | -25.5%      | -4.8%     | -7.3%    | +0.6%         |
| Single-API      | 5735336       | 5937070      | +3.5%  | +4.3%       | -1.9%     | +0.1%    | -1.0%         |
| Last 50         | 3670064       | 3771324      | +2.8%  | +3.9%       | -6.2%     | -3.9%    | +1.2%         |
| Repeat controls | 9426350       | 9564507      | +1.5%  | -1.1%       | -0.4%     | -3.3%    | -0.9%         |
| No exceptions   | 9210364       | 9202614      | -0.1%  | -1.4%       | -4.1%     | -5.0%    | +1.5%         |

Base write prices cache writes at ordinary input rates. No cache also removes read discounts. With auxiliary uses the complete recorded OpenCode session totals. The final column shows how many pairs both passed and their change in spend.

| Panel           | Input | Fresh | Generated | Base write | No cache | With auxiliary | Both passed (cost) |
| --------------- | ----- | ----- | --------- | ---------- | -------- | -------------- | ------------------ |
| All             | -0.1% | -0.6% | +5.3%     | -2.0%      | -3.3%    | -2.1%          | 149 (-3.1%)        |
| Haiku           | +3.4% | +2.3% | +9.6%     | +6.0%      | +4.6%    | +5.7%          | 77 (+4.7%)         |
| Terra           | -4.6% | -3.6% | -2.5%     | -3.3%      | -4.3%    | -3.3%          | 72 (-4.4%)         |
| Multi-API       | -5.0% | -4.2% | +4.6%     | -3.5%      | -6.6%    | -3.6%          | 17 (+1.7%)         |
| Single-API      | +3.4% | +1.5% | +5.6%     | -1.3%      | -1.1%    | -1.4%          | 132 (-3.8%)        |
| Last 50         | +2.6% | -1.8% | +6.0%     | -2.6%      | -4.6%    | -2.9%          | 91 (-3.8%)         |
| Repeat controls | +1.4% | +1.4% | +4.4%     | -0.9%      | -3.3%    | -0.9%          | 150 (-4.5%)        |
| No exceptions   | -0.3% | -1.3% | +6.3%     | -2.0%      | -4.8%    | -2.2%          | 147 (-3.3%)        |

Leave one out removes a whole task at a time. The final four columns count only pairs where both sessions called MCP. Those pairs and the joint successes above are diagnostics selected after observing outcomes.

| Panel           | Median cost change | Leave one out  | Both called | Cost  | Legacy pass | Draft pass |
| --------------- | ------------------ | -------------- | ----------- | ----- | ----------- | ---------- |
| All             | +0.3%              | [-2.8%, -1.3%] | 198         | -2.3% | 154         | 156        |
| Haiku           | +4.0%              | [+3.8%, +7.6%] | 98          | +4.4% | 80          | 82         |
| Terra           | -2.7%              | [-4.1%, -2.4%] | 100         | -3.3% | 74          | 74         |
| Multi-API       | -3.3%              | [-5.3%, -1.5%] | 45          | -3.9% | 18          | 22         |
| Single-API      | +0.7%              | [-2.3%, -0.0%] | 153         | -1.5% | 136         | 134        |
| Last 50         | +0.6%              | [-4.5%, -0.9%] | 100         | -2.9% | 93          | 92         |
| Repeat controls | +0.1%              | [-1.5%, +0.0%] | 199         | -1.0% | 155         | 158        |
| No exceptions   | +0.3%              | [-2.9%, -1.3%] | 195         | -2.3% | 152         | 153        |

## Calls and API cost by model

Fresh input includes writes. The cost columns give USD at the observed cache rates. MCP calls include tool errors. These simulated tools have no separate fee.

| Model | SDK    | MCP calls | Errors | No MCP | Fresh     | Read      | Generated | With auxiliary |
| ----- | ------ | --------- | ------ | ------ | --------- | --------- | --------- | -------------- |
| All   | legacy | 8457      | 26     | 2      | $1.065312 | $0.211129 | $0.741878 | $2.019743      |
| All   | typed  | 9155      | 33     | 0      | $1.033241 | $0.204713 | $0.737165 | $1.976655      |
| Haiku | legacy | 3647      | 15     | 2      | $0.102836 | $0.044054 | $0.116413 | $0.263989      |
| Haiku | typed  | 4575      | 13     | 0      | $0.105158 | $0.045666 | $0.127540 | $0.278924      |
| Terra | legacy | 4810      | 11     | 0      | $0.962476 | $0.167075 | $0.625465 | $1.755754      |
| Terra | typed  | 4580      | 20     | 0      | $0.928083 | $0.159047 | $0.609625 | $1.697731      |

The draft spent $0.04320 less on inference and made 698 more calls. A hypothetical uniform fee of $0.0619 per 1,000 calls would equalize total cost. A real service can charge very different rates for each operation.

## Sensitivity to session order

Both sessions have the same user prompt. The earlier original-prompt run can affect the later run's cache. This diagnostic splits pairs by which revision ran first. The task and model mix can differ between rows. A difference between rows cannot by itself identify a cache effect.

| First  | Pairs | Legacy pass | Draft pass | Input | Fresh | Cost  | No cache |
| ------ | ----- | ----------- | ---------- | ----- | ----- | ----- | -------- |
| legacy | 100   | 73          | 75         | -3.3% | -7.4% | -5.5% | -4.9%    |
| typed  | 100   | 81          | 83         | +3.9% | +7.5% | +1.2% | -1.6%    |

See [the main findings](README.md) for the client experiments and the limitations of this comparison.
