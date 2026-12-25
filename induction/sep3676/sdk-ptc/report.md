# SEP-3676 in OpenCode

[Reproduce the study](README.md) · [SDK PR](https://github.com/krubenok/typescript-sdk/pull/1) · [Conformance PR](https://github.com/krubenok/conformance/pull/1) · [SEP under review](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/3676)

**The public TypeScript SDK delivered the same values on both revisions.** Across 3,808 successful calls, the draft used 36.4% fewer response bytes than the released SDK's default compatibility output. Against an earlier-version server that supplies only a two-character acknowledgment alongside its structured value, the draft used 14.3% more bytes. The biggest savings came from eliminating the text copy of large results.

**Task success tied at 36 of 76 for each revision.** The draft used 2.2% more model input overall. These runs support the interoperability and payload-size claims for this setup. They do not establish a general improvement in token efficiency or task success.

## What ran

GitHub Copilot served 152 fresh OpenCode sessions with [full persistent Code Mode](trial.py) enabled on both sides. A simulated [PTC-Bench](https://github.com/HuanzhiMao/I-PTC/tree/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench) environment supplied the tasks, API state and unmodified grader. A local SDK server registered the same tools, schemas and implementations on both revisions. The released client read `structuredContent` directly. The draft client consumed the verified native value and retained the runtime schema for the host. Optional row formatting and extra prompt guidance were off.

Both arms ran through the [same OpenCode checkout](https://github.com/krubenok/opencode/commit/2cfe2e50f99b2249684c04091a1b37a0f69250ec) and [same SDK runtime](https://github.com/krubenok/typescript-sdk/commit/2570b9600a2f377e7e260099c21515905355fba8). OpenCode loads the experimental SDK only for the loopback benchmark endpoint. The earlier [custom adapter study](https://github.com/krubenok/harbor/tree/1a1f8efbcaa2737d80d8251a818e05643dfdc0aa/induction/sep3676/ptc) is a separate experiment.

## Live task results

Each pair uses one model and one task, with one session per revision. Input includes uncached tokens, cache writes and reads. Fresh input excludes reads. Changes are ratios of totals relative to the released control. The final two rows select subsets after observing the runs and are descriptive only.

| Sample                     | Pairs | Released pass | Draft pass | Released only | Draft only | Input  | Fresh input | Output |
| -------------------------- | ----- | ------------- | ---------- | ------------- | ---------- | ------ | ----------- | ------ |
| Five tasks, eight models   | 40    | 22            | 18         | 6             | 2          | +2.7%  | +4.9%       | -5.6%  |
| Held-out tasks, two models | 36    | 14            | 18         | 1             | 5          | +1.6%  | +2.1%       | +8.4%  |
| All recorded pairs         | 76    | 36            | 36         | 7             | 7          | +2.2%  | +3.7%       | +0.1%  |
| Both called tools          | 72    | 33            | 35         | 4             | 6          | +6.7%  | +9.1%       | +6.3%  |
| Both passed                | 29    | 29            | 29         | 0             | 0          | +15.3% | +18.4%      | +7.3%  |

## Same successful values replayed through both SDK encodings

Released bytes include the default compatibility text. The last two columns use a separate released replay with just `OK` for text. Both changes compare draft bytes with the respective released total. Draft smaller counts calls against the default.

| JSON value size      | Calls | Released bytes | Draft bytes | Change | Draft smaller | Short text bytes | vs. short text |
| -------------------- | ----- | -------------- | ----------- | ------ | ------------- | ---------------- | -------------- |
| All                  | 3808  | 4,391,398      | 2,792,238   | -36.4% | 1313          | 2,442,799        | +14.3%         |
| Below 256 bytes      | 3012  | 1,222,809      | 1,223,034   | 0.0%   | 517           | 896,707          | +36.4%         |
| 256 to 1,023 bytes   | 489   | 657,529        | 366,773     | -44.2% | 489           | 355,650          | +3.1%          |
| At least 1,024 bytes | 307   | 2,511,060      | 1,202,431   | -52.1% | 307           | 1,190,442        | +1.0%          |

Each of the three encodings returned the original value to the client in every replay. The 3,808 values came from both arms and included 3,207 objects and 601 arrays. The replay keeps the original arguments and values fixed, and measures the uncompressed HTTP response body including JSON-RPC and stream framing. It excludes requests, headers, discovery, error replies and model inference.

For 3,012 values below 256 bytes, the draft added 225 bytes in aggregate. Only 1,313 of all 3,808 individual responses got smaller with the draft. Every observed value of at least 256 bytes got smaller against the default. The break-even size depends on the schema and the amount of repeated text.

The [released protocol](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/docs/specification/2026-07-28/server/tools.mdx#structured-content) recommends a serialized text fallback. The short-text comparison changes only the released formatter to return `OK`. This is a useful size comparison for a structured consumer. It gives a text-only reader no useful result data. Only the default formatter was used for the live sessions.

## How robust is the result?

- The [five-task panel](panel.md) covers eight models. Six pairs favored the release and two favored the draft. Three release-only passes came from the same group dinner task. Omitting the two original fare tasks gives 16 versus 15 passes and 0.4% less input on the draft.
- The [18 held-out tasks](holdout.md) are the full complement of multi-API tasks in the pinned main split. Haiku and Terra passed 14 versus 18. This group used 1.6% more draft input overall and 7.7% less among the 13 pairs that passed on both sides.
- [Haiku and Terra across all 23 tasks](all-tasks.md) passed 19 versus 22 with 2.5% more draft input. A task-level bootstrap puts the middle 95% of the pass-rate differences between −4.3 and +17.4 percentage points and input differences between −8.7% and +14.7%. This reuses the two models' sessions from the other tables.
- The total weights each recorded pair equally. The five original tasks therefore have more weight than each held-out task. The bootstrap varies the task mix while keeping models together. One trial per model, task and revision leaves repeated-run variability unknown. Model and provider behavior can change.
- Both arms let programs keep native values in variables. The model sees output from cells, including errors, and can leave intermediate values in the program. Savings on the wire do not translate directly to fewer model tokens. The two arms made different calls and emitted different amounts of text.

## Where grades changed

The following observations account for all seven release-only and seven draft-only passes. They describe individual trajectories. This design cannot show that a particular protocol field caused the model's choice.

| Observed behavior            | Released only | Draft only |
| ---------------------------- | ------------- | ---------- |
| Stopped after discovery      | 3             | 1          |
| Used different fare methods  | 2             | 2          |
| Chose calendar or ride dates | 2             | 1          |
| Other task decisions         | 0             | 3          |

- **Stopped after discovery.** Luna on `ptc_multi_group_dinner_0`, MAI Code 2 Flash on `ptc_chain_1` and Grok on `ptc_combined_4` stopped on the draft. Terra stopped on the release on `ptc_chain_3`. All four reported unavailable tools after a successful MCP listing. None executed a cell. The logs establish discovery and the model response, but cannot establish what the provider presented internally. These four remain scored as failures.
- **Fare methods.** Sol and Terra selected `estimate_ride` on the draft in the dinner task. The successful released trajectories used `get_ride_estimate`. Haiku on `ptc_multi_meeting_point_0` and Terra on `ptc_yelp_uber_supermarket_route_0` showed the opposite pattern. The two methods gave different prices.
- **Dates and scheduling.** On `ptc_code_2`, MAI Code 2 filtered for September through December on the draft and got an empty ride history. The release fetched 50 rides before analysis. On `ptc_combined_0`, Haiku scheduled 18:00 on the draft without first checking calendar context. The release checked and scheduled 19:30, passing the [after-yoga check](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/ptc_combined_0.py#L34). On `ptc_combined_4`, MAI Code 2 Flash stopped on the release after looking for the outing on the wrong date. The draft updated the event and sent the simulated payment requests.
- **Other decisions.** MAI Code 2 Flash requested an unnecessary payment on the release in `ptc_code_2`. Haiku stopped before placing the order on the release in `ptc_chain_9` and missed the expected Pareto set in `ptc_yelp_uber_pareto_chinese_0`. The corresponding draft sessions passed.

## Protocol checks and limits

The [public SDK fixtures](https://github.com/krubenok/typescript-sdk/tree/c49337bc33cfa7f6685fb7f3409a3e35b065e60a/test/integration/test/__fixtures__) passed [19 server checks and 19 client checks](conformance.csv), including 226 wire messages. The independent conformance examples passed both scenarios as well. A separate [Toolathlon integration check](../README.md) exercised 41 tools across memory, filesystem and Excel with a disposable workbook. These checks cover behavior that the PTC-Bench objects and arrays cannot establish, including null, error envelopes, media, input rounds and metadata isolation.

The [SDK follow-up](https://github.com/krubenok/typescript-sdk/compare/2570b9600a2f377e7e260099c21515905355fba8...c49337bc33cfa7f6685fb7f3409a3e35b065e60a) corrected documentation, TypeDoc type visibility and a Node 20 test. The compiled JavaScript entry files compared byte-for-byte equal. We repeated the fixed-value checks with that build. We also installed the packed packages outside the workspace, ran the [consumer checks](consumer.mjs) in ESM and CommonJS, compiled the TypeScript fixtures and reproduced the 38 conformance results.

The [trace audit](verify.py) reconciled 936 Code Mode cells and 3,833 MCP calls. There were 25 tool errors. Ten invalid argument attempts stopped locally. Of 36 interrupted JavaScript promises, four had no observed MCP reply. A failed cell can interrupt a sibling promise even after a reply arrived. The audit matched completed calls by tool name and arguments and found no recorded SDK schema or transport failures in the scored runs.

An earlier [20-session development run](development.csv) used an older SDK build and a 2025 control. A connection reset affected a Terra draft session. The complete development run is separate from these totals. A prior startup attempt ended before listing or executing a model cell. The static benchmark catalog now disables change notifications and the gateway retains connections through the trial deadline. No failed grade was retried to improve a score.

The proposal has no assigned protocol date. The tests use `draft-sep-3676`. See the [requirements](https://github.com/krubenok/conformance/blob/88c6513974443e212245c6c72e72e813670a25fc/src/seps/sep-3676.yaml) for remaining host responsibilities. This study does not certify arbitrary schemas, URI permissions, UI authorization, host rendering, direct chat performance or compatibility with future revisions.
