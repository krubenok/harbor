# SEP-3676 in OpenCode · inference cost and task success

[Design](plan.md) · [Reproduction](reproduction.md) · [OpenCode change](https://github.com/krubenok/opencode/compare/2cfe2e50f99b2249684c04091a1b37a0f69250ec...28153dc04778d0800650e44919ad716dbb36e969) · [SDK PR](https://github.com/krubenok/typescript-sdk/pull/1) · [SEP](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/seps/3676-unified-typed-tool-results.md)

**Keep the original Code Mode instructions.** With full persistent Code Mode on both SDK revisions, the draft passed four more tasks across 200 task-model pairs. Estimated inference spend fell 2.1% and cost per success fell 4.6%. Total tokens rose 0.1%. The evidence is consistent with small gains or losses in cost and success. It does not establish a general improvement.

[Main comparison](defaults.md) · [Client experiments](client-experiments.md) · [New 50 tasks](complete.md) · [Offline verification](check.py)

## Original instructions, all 100 main tasks

We used the first original-prompt pair for each task and model. [The selection rule](plan.md#default-behavior-on-the-entire-main-split) was fixed after the first experiments and before running the last 50 tasks. This is an exploratory comparison. Its 400 sessions are part of the 856 published here.

| Model and protocol |  Passes | Mean score | Input + generated |  API USD | USD/pass |
| ------------------ | ------: | ---------: | ----------------: | -------: | -------: |
| Haiku, released    |  80/100 |      0.881 |         5,461,208 | $0.26330 | $0.00329 |
| Haiku, draft       |  84/100 |      0.921 |         5,663,255 | $0.27836 | $0.00331 |
| Terra, released    |  74/100 |      0.842 |         4,236,909 | $1.75502 | $0.02372 |
| Terra, draft       |  74/100 |      0.852 |         4,045,642 | $1.69675 | $0.02293 |
| Both, released     | 154/200 |      0.862 |         9,698,117 | $2.01832 | $0.01311 |
| Both, draft        | 158/200 |      0.887 |         9,708,897 | $1.97512 | $0.01250 |

Haiku accounted for the extra completions. Terra accounted for the savings. Their token prices differ. Haiku spent 5.7% more and Terra spent 3.3% less. Pricing all input as uncached still gives a 3.3% saving overall. [Billing both arms for every call](defaults.md#calls-and-api-cost-by-model) could change the answer. The draft made 9,155 calls versus 8,457. A uniform fee of $0.062 per 1,000 calls would erase the observed total inference saving.

- **Uncertainty.** The draft won nine pairs and lost five. The task-level 95% intervals range from −1.5 to +6.0 percentage points for success, −6.5% to +2.2% for spend and −11.7% to +2.4% for cost per pass. Only 99/200 pairs cost less on the draft. See the [task, cache, order and repeat sensitivities](defaults.md).
- **Longer chains.** Across the 23 multi-API tasks the draft passed 23/46 versus 18/46 and spent 3.7% less. The 17 pairs both passed cost 1.7% more on the draft. Across the 77 single-API tasks it passed 135/154 versus 136/154. On the final 50 single-API tasks alone, it passed 92/100 versus 93/100 and spent 2.9% less.
- **Trace exceptions.** Two tasks in this comparison involved a [background job and a timeout after the answer](client-experiments.md#audit-exceptions) or [an empty catalog](client-experiments.md#follow-up-with-pagination). Removing both tasks on both models leaves 154/196 draft passes versus 152/196 released and a 2.2% saving. All headline totals include the original failures.
- **Lost pairs.** The draft missed a timing constraint, left too much time between meetings, gave an unexpected business category and failed to remove playlist entries. In a fifth loss, the draft selected the right playlists, shares and artist pairs but reversed the artist order in three entries. The [verifier](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/ptc_spotify_artist_concentration.py#L21-L40) checks their exact order. These observations identify failed checks. They do not identify the protocol as their cause.

## Which optimizations helped?

[Extra guidance](client-experiments.md) cut estimated spend on the draft at a cost in successful completions. The first instruction took the draft from 42 to 40 passes in 68 pairs and saved 16.7%. A second instruction kept pagination visible. It took the draft from 40 to 36 passes in 58 pairs and saved 6.6%. The two studies overlap on the multi-API tasks. Neither supports enabling guidance by default. Compact row display reduced the affected output bytes by 30% but increased full-session spend by 5.5%. The [net OpenCode change](https://github.com/krubenok/opencode/blob/28153dc04778d0800650e44919ad716dbb36e969/packages/core/src/codemode/instructions.ts#L21-L28) is eight lines of opt-in prompt handling. There is no SDK change.

The [server-only study](plan.md#reusing-the-record-schema-in-list-results) tests whether declaring the fields of list items lets programs skip detail calls. This snapshot includes its design. Its sessions are separate from these results.

## What reached the client and the model

- [Fixed responses](fidelity.csv). We replayed all 17,553 successful results in the main comparison through the SDK on all three encodings. All restored the same values. Draft responses used 17,605,965 bytes, 36.1% fewer than the 27,547,200 bytes with the released SDK's default matching text copy. They used 20.2% more than the 14,645,273 bytes with only `OK` as the released text. These are response body sizes, independent of inference pricing.
- [Discovery](discovery.csv). The 100 catalogs contained 1,660 tool entries across 78 distinct tools. One full search per catalog used 995,524 bytes on the released path and 977,571 on the draft. Printing signatures and cursors for all 219 pages used 446,115 and 428,162 bytes respectively. A signatures-only display omits descriptions that can matter for choosing the right action.
- [Multi-call cells](cells.csv). Of 673 cells with multiple completed calls, 611 had unambiguous result sizes and no mixed operations. On the draft, these 311 cells received 4,917,827 bytes of native JSON values and displayed 1,111,112 bytes of text. On the released path, 300 cells received 4,225,193 bytes and displayed 1,030,885. The programs and calls differ. This shows how both hosts can keep intermediate data in program memory. [The calculation](reproduction.md#local-verification-and-redaction) excludes later cells and final answers.

For example, Haiku used 295 detail calls in one draft cell on `ptc_spotify_top_artists_0`. It received 30,656 bytes of track data and emitted 153 bytes. The released run used 18 playlist lookups to get the tracks. Both passed. Declaring which fields the playlist already supplies could make this cheaper route easier to find.

## What the experiment compares

The [released revision](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/docs/specification/2026-07-28/server/tools.mdx#structured-content) already supports structured results and optional output schemas. These benchmark servers provide both on every tool. SEP-3676 requires schemas and a single native value, so clients can rely on this contract across conforming servers. Savings that also appear on the released control are evidence for how to present typed tools. They do not establish a separate effect of the draft envelope.

## Reading the tables

Each row uses one model or both models pooled. Both means the sum across all sessions, so the more expensive model contributes more to the dollar total. Separate rows show the effect for each model. PTC-Bench [scores each attempt](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/core.py#L167-L170). A pass requires every check. Mean score averages the fraction of checks passed in each session. We added this secondary measure after examining the guidance results. It does not change the pass criterion. Input includes cache reads and writes. Fresh input excludes reads. Visible output and reasoning are separate in the [OpenCode session counters](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/session/usage.ts#L11-L35).

| Label  | Meaning                                                                                                 |
| ------ | ------------------------------------------------------------------------------------------------------- |
| legacy | July 2026 SDK control, advertised output schemas, `content` and `structuredContent`                     |
| typed  | Draft SDK, `result` and `resultSchema` checked against the advertised contract                          |
| search | Ordinary on-demand discovery with the original instructions                                             |
| items  | Original instructions, server declares the existing detail record type for six lists                    |
| guide  | On-demand discovery with the short cue                                                                  |
| pages  | On-demand discovery with cursor preservation and selective description lookup                           |
| stubs  | Pilot only, pin all callable signatures for the selected namespace if they fit 12,288 UTF-16 code units |
| both   | Pilot only, combine the pinned catalog and the cue                                                      |
| rows   | Separate test, add schema-aware rendering of explicitly emitted record arrays to the cue                |

We ran full persistent Code Mode on both sides through GitHub Copilot. The [PTC-Bench simulator](https://github.com/HuanzhiMao/I-PTC/tree/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench) provides the services. The [adapter](../ptc/ptcadapter.py) supplies `outputSchema` from the benchmark tool documentation. Both protocols go through the real public SDK client, server and Streamable HTTP transport. Programs receive native values in both arms. A host can keep an intermediate result out of model context by retaining it in a variable.

All conditions use the same user prompt within each task. The original prompt includes [a shared instruction](../sdk-ptc/trial.py) to keep intermediate results in persistent variables and pass values directly between tools. Reported intervals resample whole tasks with their models and conditions together. They describe sensitivity to task selection. They cannot estimate the variability of repeatedly running a given model on the same task. Cost per pass divides total spend, including failures, by the count of passes. Some small panels produce resamples with no passes, where that ratio is undefined.

### What the matched control isolates

The same handler serves each tool on both revisions. The [released path](https://github.com/krubenok/opencode/blob/28153dc04778d0800650e44919ad716dbb36e969/packages/core/src/mcp/client.ts) already delivers structured values to Code Mode. The [draft adapter](https://github.com/krubenok/opencode/blob/28153dc04778d0800650e44919ad716dbb36e969/packages/core/src/mcp/sep3676.ts) calls `callToolValueWithSchema` and keeps the validated schema available to the host. The [signature printer](https://github.com/krubenok/opencode/blob/28153dc04778d0800650e44919ad716dbb36e969/packages/codemode/src/codemode/tool-runtime.ts#L183-L204) uses compact return types on the draft and documents optional runtime schema access for dynamic results. All these behaviors predate the prompt experiment.

The studies test an implementation of the draft, including this printing choice. The protocol does not prescribe a prompt or a rendering. A host using the same guidance on a released server must account for the fact that a tool can omit its output schema or return only text.

## API pricing

These are **estimated direct API equivalents**, independent of any Copilot subscription bill. [The rate checker](rates.py) reads the direct providers in the [pinned OpenCode catalog](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/models-dev/snapshot.txt). The table gives USD per million text tokens with the shortest listed cache write duration.

| Model            | Uncached input | Cache read | Cache write | Duration | Output and reasoning |
| ---------------- | -------------: | ---------: | ----------: | -------: | -------------------: |
| Claude Haiku 5.5 |          $0.10 |      $0.01 |      $0.125 |    5 min |                $0.50 |
| GPT-6.1 Terra    |          $1.00 |      $0.05 |       $1.25 |   30 min |                $5.00 |

For each assistant step we multiply the separate token counts by their rates and divide by one million. Output pricing covers visible and reasoning tokens exactly once. We check the result against OpenCode's recorded step cost. The exporter checks that no single input exceeds its provider's first long-context threshold, 100,000 or 272,000 tokens respectively. Each CSV records the estimated price in billionths of a dollar under `cost_nusd`.

Observed cache behavior can depend on routing and earlier sessions. Each comparison includes two alternative prices. One charges writes at ordinary input rates. The other prices every input token as uncached. The primary totals cover the model steps that solve the task. We also report OpenCode's complete recorded session estimate, including auxiliary usage. The session store retains aggregate counters even when the event naming the source is unavailable. Each nonzero difference matches the residual token counts priced at the pinned Haiku rates, even in Terra sessions. This accounting check cannot identify the request or model. The export records the residual token counters with an `aux_` prefix and the inclusive estimate as `session_cost_nusd`. Neither measure includes subscriptions, tool execution costs or data transfer. No byte-to-token conversion enters the calculation.

## Implementation checks

The [SDK commit](https://github.com/krubenok/typescript-sdk/commit/c49337bc33cfa7f6685fb7f3409a3e35b065e60a) was fixed across all experiments. It passed [19 client checks and 19 server checks](../sdk-ptc/conformance.csv) against the [independent conformance CLI](https://github.com/krubenok/conformance/commit/88c6513974443e212245c6c72e72e813670a25fc). The runner examined 192 client-side and 34 server-side wire messages. The exported check names and outcomes matched the previous SDK study byte for byte.

PTC-Bench exercises objects and arrays over a loopback gateway with simulated services. These results do not establish performance for text-only chat, media, arbitrary schemas, production network latency or paid third-party API calls. The [client experiments](client-experiments.md) describe failed approaches, observed errors and the limits of individual trace interpretations.
