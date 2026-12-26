# SEP-3676 in OpenCode · inference cost and task success

[Design](plan.md) · [Reproduction](reproduction.md) · [OpenCode change](https://github.com/krubenok/opencode/compare/2cfe2e50f99b2249684c04091a1b37a0f69250ec...cf8e1562f6682ad4629078645b720a263bf94203) · [SDK PR](https://github.com/krubenok/typescript-sdk/pull/1) · [SEP](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/seps/3676-unified-typed-tool-results.md)

## What changed

OpenCode can use the type signatures it already builds from MCP discovery. A short opt-in instruction encourages the model to show the signatures, keep intermediate values in the program and inspect a small sample before acting. The model can still ask for full tool and argument descriptions.

> Use typed MCP values directly. For discovery, show only signatures via `(await search(...)).items.map(t => t.signature)`. Check assumptions on a small projection before filtering or acting.

The final change is eight lines in [Code Mode instructions](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/codemode/instructions.ts#L21-L28), including comments and the opt-in guard. Set `OPENCODE_SEP3676_GUIDANCE=types` in the benchmark client. Unset it for the original prompt. Search, result handling, validation, permissions, the task prompt, the simulator and the grader stay the same. The [SDK](https://github.com/krubenok/typescript-sdk/commit/c49337bc33cfa7f6685fb7f3409a3e35b065e60a) needs no changes.

The [released revision](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/docs/specification/2026-07-28/server/tools.mdx#structured-content) already supports structured results and optional output schemas. These benchmark servers provide both on every tool. SEP-3676 requires schemas and a single native value, so clients can rely on this contract across conforming servers. Savings that also appear on the released control are evidence for how to present typed tools. They do not establish a separate effect of the draft envelope.

## Reading the tables

Each row uses one model or both models pooled. Both means the sum across all sessions, so the more expensive model contributes more to the dollar total. Separate rows show the effect for each model. An attempt ends with the upstream verifier's pass or fail. Total spend divided by passes includes the full cost of every failed attempt. Input includes cache reads and writes. Fresh input excludes reads. Visible output and reasoning are separate in the [OpenCode session counters](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/session/usage.ts#L11-L35).

| Label  | Meaning                                                                                                 |
| ------ | ------------------------------------------------------------------------------------------------------- |
| legacy | July 2026 SDK control, advertised output schemas, `content` and `structuredContent`                     |
| typed  | Draft SDK, `result` and `resultSchema` checked against the advertised contract                          |
| search | Ordinary on-demand discovery with the original instructions                                             |
| guide  | On-demand discovery with the short cue                                                                  |
| stubs  | Pilot only, pin all callable signatures for the selected namespace if they fit 12,288 UTF-16 code units |
| both   | Pilot only, combine the pinned catalog and the cue                                                      |
| rows   | Separate test, add schema-aware rendering of explicitly emitted record arrays to the cue                |

We ran full persistent Code Mode on both sides through GitHub Copilot. The [PTC-Bench simulator](https://github.com/HuanzhiMao/I-PTC/tree/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench) provides the services. The [adapter](../ptc/ptcadapter.py) supplies `outputSchema` from the benchmark tool documentation. Both protocols go through the real public SDK client, server and Streamable HTTP transport. Programs receive native values in both arms. A host can keep an intermediate result out of model context by retaining it in a variable.

## API pricing

These are **estimated direct API equivalents**, independent of any Copilot subscription bill. [The rate checker](rates.py) reads the direct providers in the [pinned OpenCode catalog](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/models-dev/snapshot.txt). The table gives USD per million text tokens with the shortest listed cache write duration.

| Model            | Uncached input | Cache read | Cache write | Duration | Output and reasoning |
| ---------------- | -------------: | ---------: | ----------: | -------: | -------------------: |
| Claude Haiku 5.5 |          $0.10 |      $0.01 |      $0.125 |    5 min |                $0.50 |
| GPT-6.1 Terra    |          $1.00 |      $0.05 |       $1.25 |   30 min |                $5.00 |

For each assistant step we multiply the separate token counts by their rates and divide by one million. Output pricing covers visible and reasoning tokens exactly once. We check the result against OpenCode's recorded step cost. The exporter checks that no single input exceeds its provider's first long-context threshold, 100,000 or 272,000 tokens respectively. Each CSV records the estimated price in billionths of a dollar under `cost_nusd`.

Observed cache behavior can depend on routing and earlier sessions. Each comparison includes two alternative prices. One charges writes at ordinary input rates. The other prices every input token as uncached. The primary totals cover the model steps that solve the task. We also report OpenCode's complete recorded session estimate, including auxiliary usage. The session store retains aggregate counters even when the event naming the source is unavailable. The difference is consistent with a small background request such as title generation. The export records the residual token counters with an `aux_` prefix and the inclusive estimate as `session_cost_nusd`. Neither measure includes subscriptions, tool execution costs or data transfer. No byte-to-token conversion enters the calculation.

## Why the up-front catalog was dropped

On the [first five-task pilot](pilot.md), the draft's up-front signatures cut cost from $0.15731 to $0.10338 but reduced passes from 4 to 2 out of 10. Cost per pass rose 31.4%. Both losses were Haiku runs. In the calendar chain the model queried a specific date before establishing the service's current date. In the ride-history task it applied a date window before inspecting the available history. These are observations about individual trajectories. They do not identify a causal effect of any one missing description.

In the [second pilot](cue.md), holding the short cue fixed, the draft passed 5/10 with on-demand discovery and 2/10 with pinned signatures. The cheaper pinned version again cost more per success. Both pilots use the same five tasks and are excluded from the larger comparisons. The [pilot checkout](https://github.com/krubenok/opencode/commit/f688d59ea4eae0a4dc449a6908f4092900c928db) preserves the implementation for replication.
