# SEP-3676 across eight models in OpenCode

The 40 new sessions produced 11/20 passes for typed MCP and 10/20 for legacy. Total input fell 13.6%, with Grok accounting for 73% of the net reduction. Input excluding cache reads increased 2.1%. Among nine pairs that succeeded both ways, the respective changes were −8.3% and −6.9%. Eight pairs failed both ways. All 40 sessions were verified, covering 299 Code Mode cells and 1,451 MCP calls with 30 MCP tool errors and no detected resource-limit failures.

Pooling the four new and four previous models gives 23/40 typed and 21/40 legacy successes. Removing the two fare tasks changes this to 16/24 and 17/24. Input savings persisted in that sensitivity check. These results support further testing of input efficiency. The small sample and unstable grading make the pass-rate difference inconclusive.

Tables show legacy / typed. Deltas compare typed totals against legacy. Input includes cache reads and writes, and excluding reads retains writes. These are token counts, not billing estimates. Each pair matches a model and task. The successful subset is selective.

## Design and checks

Each new model ran once on each side of five matched tasks. Both arms used GitHub Copilot in [OpenCode 818a7347](https://github.com/krubenok/opencode/commit/818a7347) with full_codemode and codemode_repl. The server exposed legacy MCP content and structuredContent with outputSchema or SEP-3676 native values with resultSchema. The same tools, prompts, simulator and upstream verifiers were used for each arm. The panel repeats the five-task selection used with Luna and MAI Code 2. The other four models are historical runs on those same tasks. All actions were simulated.

The audit matched CLI step usage to the assistant messages in OpenCode by session ID and verified model, persisted REPL state and execute-only use. One Flash session's session-level reasoning counter differed from its messages. Every individual step matched its stored message. The analysis uses step counts for usage. Script errors and MCP error responses are distinct. No changes to grading were applied.

## Limits of the benchmark

- [Two fare tools](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e/ptc_bench/eval_checker/multi_turn_eval/func_source_code/uber_api.py#L86) use different calculations. In group dinner, Flash and Sol chose the address-based estimator under legacy and the coordinate-based estimator under typed. Only the latter matched the reference answer.
- On the food-and-boba route, the simulator's $8 minimum per leg produces eight ties at $24 among ten eligible pairs. The [verifier](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e/ptc_bench/eval_checker/verifiers/ptc_yelp_uber_food_boba_route_0.py) accepts either direction but only one pair of venues. Six of eight new runs gave a different tied pair at $24. All eight failed. The offline tie check verifies cost and eligibility only.
- The host date differed from the simulated date. Sol used the host date on ride history and declined to complete dinner coordination after finding a date conflict in both arms.
- Flash's typed team-outing run created an empty playlist. Legacy added the ten requested tracks. This accounts for a large difference in token use on that pair.
- The two-task exclusion is a sensitivity check. Even the remaining scenarios involve simulated time or tools that may have ambiguous behavior. Five tasks with a single repetition cannot establish general performance differences or model rankings.

## New models

| Group | Pairs | Passed | Input | Δ | Excluding cache reads | Δ | Output | Calls | Script errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grok-4.7 | 5 | 4 / 4 | 965,662 / 751,809 | -22.1% | 124,702 / 112,449 | -9.8% | 18,672 / 17,340 | 260 / 235 | 9 / 10 |
| mai-code-2-flash | 5 | 3 / 3 | 423,336 / 341,399 | -19.4% | 78,248 / 97,687 | +24.8% | 8,271 / 8,149 | 174 / 160 | 8 / 7 |
| claude-sonnet-5.6 | 5 | 3 / 3 | 485,564 / 494,649 | +1.9% | 80,289 / 76,280 | -5.0% | 9,177 / 9,328 | 193 / 179 | 3 / 2 |
| gpt-6.1-sol | 5 | 0 / 1 | 290,268 / 282,509 | -2.7% | 42,744 / 46,275 | +8.3% | 5,223 / 5,121 | 122 / 128 | 0 / 0 |
| All pairs | 20 | 10 / 11 | 2,164,830 / 1,870,366 | -13.6% | 325,983 / 332,691 | +2.1% | 41,343 / 39,938 | 749 / 702 | 20 / 19 |
| Both passed | 9 | 9 / 9 | 1,095,039 / 1,003,632 | -8.3% | 169,847 / 158,130 | -6.9% | 21,723 / 20,620 | 253 / 230 | 11 / 9 |
| Excluding two fare tasks | 12 | 9 / 8 | 1,238,798 / 1,158,017 | -6.5% | 185,643 / 184,280 | -0.7% | 23,023 / 23,277 | 287 / 276 | 12 / 8 |

- input fell in 11/20 pairs. Median change -9.2%.
- excl_reads fell in 9/20 pairs. Median change +8.7%.
- output fell in 12/20 pairs. Median change -1.2%.

| Group | Pairs | Passed | Input | Δ | Excluding cache reads | Δ | Output | Calls | Script errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ptc_multi_group_dinner_0 | 4 | 1 / 3 | 413,351 / 270,090 | -34.7% | 69,258 / 54,181 | -21.8% | 8,155 / 6,062 | 193 / 162 | 4 / 5 |
| ptc_yelp_uber_food_boba_route_0 | 4 | 0 / 0 | 512,681 / 442,259 | -13.7% | 71,082 / 94,230 | +32.6% | 10,165 / 10,599 | 269 / 264 | 4 / 6 |
| ptc_code_2 | 4 | 3 / 3 | 188,394 / 175,090 | -7.1% | 40,361 / 43,660 | +8.2% | 7,530 / 7,392 | 20 / 13 | 3 / 3 |
| ptc_chain_1 | 4 | 3 / 3 | 329,087 / 385,773 | +17.2% | 46,212 / 52,594 | +13.8% | 4,065 / 3,932 | 35 / 36 | 5 / 1 |
| ptc_combined_4 | 4 | 3 / 2 | 721,317 / 597,154 | -17.2% | 99,070 / 88,026 | -11.1% | 11,428 / 11,953 | 232 / 227 | 4 / 4 |

## All eight models

| Group | Pairs | Passed | Input | Δ | Excluding cache reads | Δ | Output | Calls | Script errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grok-4.7 | 5 | 4 / 4 | 965,662 / 751,809 | -22.1% | 124,702 / 112,449 | -9.8% | 18,672 / 17,340 | 260 / 235 | 9 / 10 |
| mai-code-2-flash | 5 | 3 / 3 | 423,336 / 341,399 | -19.4% | 78,248 / 97,687 | +24.8% | 8,271 / 8,149 | 174 / 160 | 8 / 7 |
| claude-sonnet-5.6 | 5 | 3 / 3 | 485,564 / 494,649 | +1.9% | 80,289 / 76,280 | -5.0% | 9,177 / 9,328 | 193 / 179 | 3 / 2 |
| gpt-6.1-sol | 5 | 0 / 1 | 290,268 / 282,509 | -2.7% | 42,744 / 46,275 | +8.3% | 5,223 / 5,121 | 122 / 128 | 0 / 0 |
| gpt-6-luna | 5 | 3 / 2 | 450,682 / 334,705 | -25.7% | 64,951 / 53,892 | -17.0% | 7,045 / 6,473 | 158 / 124 | 3 / 0 |
| mai-code-2 | 5 | 3 / 4 | 348,467 / 301,034 | -13.6% | 84,275 / 69,098 | -18.0% | 6,994 / 7,269 | 135 / 130 | 3 / 3 |
| claude-haiku-5.5 | 5 | 4 / 4 | 478,078 / 433,715 | -9.3% | 60,999 / 56,409 | -7.5% | 11,573 / 10,250 | 150 / 134 | 2 / 2 |
| gpt-6.1-terra | 5 | 1 / 2 | 250,638 / 255,204 | +1.8% | 52,599 / 57,844 | +10.0% | 3,844 / 4,536 | 120 / 145 | 1 / 0 |
| All pairs | 40 | 21 / 23 | 3,692,695 / 3,195,024 | -13.5% | 588,807 / 569,934 | -3.2% | 70,799 / 68,466 | 1,312 / 1,235 | 29 / 24 |
| Both passed | 18 | 18 / 18 | 1,917,665 / 1,667,467 | -13.0% | 303,707 / 270,025 | -11.1% | 38,068 / 34,136 | 484 / 440 | 15 / 10 |
| Excluding two fare tasks | 24 | 17 / 16 | 2,198,125 / 2,002,009 | -8.9% | 350,527 / 323,907 | -7.6% | 41,091 / 40,826 | 531 / 494 | 18 / 11 |

- input fell in 25/40 pairs. Median change -17.0%.
- excl_reads fell in 20/40 pairs. Median change -0.7%.
- output fell in 24/40 pairs. Median change -1.2%.

| Group | Pairs | Passed | Input | Δ | Excluding cache reads | Δ | Output | Calls | Script errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ptc_multi_group_dinner_0 | 8 | 3 / 5 | 619,957 / 448,530 | -27.7% | 113,633 / 87,489 | -23.0% | 12,262 / 9,520 | 322 / 288 | 4 / 6 |
| ptc_yelp_uber_food_boba_route_0 | 8 | 1 / 2 | 874,613 / 744,485 | -14.9% | 124,647 / 158,538 | +27.2% | 17,446 / 18,120 | 459 / 453 | 7 / 7 |
| ptc_code_2 | 8 | 5 / 6 | 340,890 / 323,373 | -5.1% | 72,460 / 76,337 | +5.4% | 11,213 / 12,189 | 34 / 25 | 4 / 5 |
| ptc_chain_1 | 8 | 6 / 6 | 585,670 / 635,748 | +8.6% | 94,727 / 88,246 | -6.8% | 7,270 / 7,345 | 64 / 65 | 6 / 2 |
| ptc_combined_4 | 8 | 6 / 4 | 1,271,565 / 1,042,888 | -18.0% | 183,340 / 159,324 | -13.1% | 22,608 / 21,292 | 433 / 404 | 8 / 4 |

## New pairs with different grades

- mai-code-2-flash ptc_multi_group_dinner_0 typed passed. Failed checks restaurant_name,business_id,cost_me,cost_Mia,cost_Jake,total_combined_cost
- mai-code-2-flash ptc_combined_4 legacy passed. Failed checks spotify_has_tracks,spotify_correct_tracks
- gpt-6.1-sol ptc_multi_group_dinner_0 typed passed. Failed checks restaurant_name,business_id,cost_me,cost_Mia,cost_Jake,total_combined_cost
