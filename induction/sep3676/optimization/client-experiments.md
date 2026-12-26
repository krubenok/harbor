# Client changes tested in OpenCode

[Main findings](README.md) · [Design](plan.md) · [Reproduction](reproduction.md) · [Pricing](README.md#api-pricing)

## Discovery instructions

OpenCode already builds TypeScript signatures from MCP discovery. We tested one short, opt-in instruction at a time. Both versions let a program retain the complete values, inspect a small sample and ask for descriptions on demand. Here is the first instruction (`guide`).

> Use typed MCP values directly. For discovery, show only signatures via `(await search(...)).items.map(t => t.signature)`. Check assumptions on a small projection before filtering or acting.

The first example omitted the paging cursor. On multi-API tasks the draft displayed a `next` key in 1 of 65 search cells with this suggestion, down from 39 of 60 without it. Some runs missed tools or used similar tools with different inputs. These observations motivated the second instruction (`pages`).

> Use typed MCP values directly. For `r = await search(...)`, show `({signatures: r.items.map(t => t.signature), next: r.next})`. Follow `next` for missing tools. Read descriptions when signatures are ambiguous. Check a small sample before filtering or acting.

The net client change is eight lines in [Code Mode instructions](https://github.com/krubenok/opencode/blob/28153dc04778d0800650e44919ad716dbb36e969/packages/core/src/codemode/instructions.ts#L21-L28), including comments and the opt-in guard. Set `OPENCODE_SEP3676_GUIDANCE=types` in the benchmark client on the [corresponding checkout](reproduction.md#fresh-live-runs). Unset it for the original prompt. Search, result handling, validation, permissions, the task prompt, the simulator and the grader stay the same. The [SDK](https://github.com/krubenok/typescript-sdk/commit/c49337bc33cfa7f6685fb7f3409a3e35b065e60a) needs no changes.

## First experiment

Across [34 tasks on two models](pooled.md), the first instruction reduced the draft's input by 10.5%, generated tokens by 1.2% and API spend by 16.7%. It cost less on 51/68 pairs. The number of passes fell from 42 to 40. The mean verifier score fell from 0.796 to 0.740. Its estimated cost per pass fell 12.5%, but the task resampling interval ranged from a 27.3% saving to a 4.0% increase.

| Condition                   | Passes | Input plus generated |  API USD | USD per pass |
| --------------------------- | -----: | -------------------: | -------: | -----------: |
| Released, original prompt   |  37/68 |            4,458,197 | $0.84583 |     $0.02286 |
| Released, first instruction |  38/68 |            3,703,228 | $0.65150 |     $0.01714 |
| Draft, original prompt      |  42/68 |            4,222,619 | $0.81314 |     $0.01936 |
| Draft, first instruction    |  40/68 |            3,789,890 | $0.67771 |     $0.01694 |

Against the released default, the draft plus guidance saved 19.9% in spend. Against the released control with the same guidance, the draft cost 4.0% more, with two additional passes. The matched comparison measures the change in the SDK and client path on these servers. It includes the client's choice of how to print types.

The [single-service tasks](transfer.md) were particularly sensitive to caching. Draft passes rose from 23 to 24 of 32 and input rose 9.5%. With measured caching the draft cue saved 3.1% in spend. Pricing every input as uncached would have increased spend 12.2%.

### What the first instruction missed

On the [18 multi-API tasks](confirm.md), the draft with `guide` spent $0.37452, down from $0.50018 with `search`. Cost fell in 28 of 36 pairs and by 18.7% among the 14 pairs where both passed. The trade-off was 16 passes instead of 19. Two grades improved and five regressed. Two of the losses involved unavailable location information and two involved choosing between similar fare tools. The traces suggested checking pagination and descriptions, but they cannot establish why the model made a particular choice.

The lower cost also appeared on the released revision, where guidance cut spend by 29.3%. With identical guidance both revisions passed 16/36 and the draft cost 2.1% less. The interval for this last difference spanned a 9.8% saving to a 7.1% increase.

A grade can hide extra calls. In the [single-service sample](transfer.md), all four guided runs of `ptc_loop_6` passed while collectively making 50 attempts to rate undelivered orders. The simulator rejected those calls. Some requirements for invoking a tool are described in prose. Clients should keep that information accessible, especially before actions that change state. API costs here exclude fees a real tool might charge per call.

### Audit exceptions

The [transfer panel](transfer.md#sensitivity-to-incomplete-client-traces) includes two unusual tasks. On `ptc_calendar_pairing_frequency_0`, the SDK listed five tools but the initial OpenCode catalog was empty in one released Haiku session with guidance. It stopped without making a call and failed. We cannot establish whether the guidance reached the model in that session.

On `ptc_grocery_gift_card_0`, two Terra runs made 54 repeated SDK calls during background work. There were 52 in the released original-prompt arm and two in the guided draft. The gateway recorded all 54. The [client trace check](reproduction.md#background-jobs) relies on matching foreground calls and completed job receipts for these repeats. One released Haiku process hit the 900-second limit after the model had stopped. We recovered the answer and all ten model steps from the session store, rechecked 52 read-only calls against the simulator and kept the failed grade.

Omitting only the grocery task gives 40/66 passes at $0.72275 for the original draft prompt and 38/66 at $0.56694 with the first instruction. [Removing both tasks everywhere](pooled.md#sensitivity-to-incomplete-client-traces) leaves 64 pairs. The first draft instruction still reduces spend ($0.70064 to $0.54504) and passes (38 to 36). All primary estimates retain the original attempts.

## Follow-up with pagination

[The second instruction](revised.md) made pagination more visible. Under the draft, a cursor appeared in 26 of 27 search cells where an unfiltered search had more results, up from 19 of 33. The number of cells that actually passed a positive offset fell from 20 to 13. Visibility alone did not ensure the program found the right tools.

| Condition                    | Passes | Input plus generated |  API USD | USD per pass |
| ---------------------------- | -----: | -------------------: | -------: | -----------: |
| Released, original prompt    |  35/58 |            3,465,880 | $0.64723 |     $0.01849 |
| Released, second instruction |  38/58 |            3,226,853 | $0.64483 |     $0.01697 |
| Draft, original prompt       |  40/58 |            3,388,489 | $0.63084 |     $0.01577 |
| Draft, second instruction    |  36/58 |            3,024,441 | $0.58937 |     $0.01637 |

The second instruction cut draft token count by 10.7% and estimated spend by 6.6%. It cost less in 44/58 pairs. One grade improved and five regressed. The mean verifier score fell from 0.825 to 0.757. Cost per success rose 3.8%, with a task resampling interval from a 15.5% saving to a 28.6% increase. On the 35 pairs where both passed, the saving in spend was 1.3%. Giving the same instruction to both revisions produced an 8.6% saving for the draft, with two fewer passes.

- [Multi-API tasks](paging.md) made up all five draft regressions. Haiku went from 12 passes to nine, Terra from eight to six. The traces included two choices of a different fare tool, a payment sent instead of requested in the simulator, an event scheduled without meeting a timing constraint and a stop on a location task. A lower token count can accompany a wrong action.
- [New single-API tasks](fresh.md) improved from 20 to 21 passes with the draft. Terra gained a calendar scheduling task. Estimated spend fell 2.3%, but rose 5.0% at uncached rates. Both revisions with guidance passed 21/22.
- One released Haiku run on `ptc_grocery_set_cover_0` stopped with an empty initial catalog despite successful SDK discovery. [Omitting that task in all conditions](revised.md#sensitivity-to-incomplete-client-traces) leaves 38 versus 34 draft passes with original and revised instructions respectively. The original accounting includes this failed session.

### How much do repeated runs change?

We have two sets of unchanged controls on the 18 multi-API tasks. [The checker](check.py) matches each of the 36 task-model pairs across runs. With original instructions, grades changed for 3/36 on the released revision and 5/36 on the draft. The median absolute changes in per-pair cost were 17.6% and 12.1%. A repeat of the first draft instruction in the display control changed 5/36 grades with a median absolute change in cost of 14.0%. The experiments have different single-service samples and run times. They do not establish a ranking of the two instructions.

## Compact displays

In the [display experiment](display.md), the renderer changed 36 displays in 17 of 36 treatment sessions. All 50 expanded arrays matched their SDK values, covering 625 records. On the affected outputs alone, compact tables with a legend reduced UTF-8 bytes by 30.0%. Across full sessions, spend rose 5.5% ($0.36574 to $0.38582) and passes moved from 15 to 16. Six of seven changed grades occurred in pairs where the treatment never rendered a table. The evidence supports keeping this display option off by default.

For a separate [Toolathlon spreadsheet check](reproduction.md#separate-spreadsheet-display-check), the same renderer reduced a 968-cell range from 89,558 to 45,174 characters. With a constant for shared validation metadata the display used 21,044 characters. Both converted back exactly. This fixture measures display size only.

## Why the up-front catalog was dropped

On the [first five-task pilot](pilot.md), the draft's up-front signatures cut cost from $0.15731 to $0.10338 but reduced passes from 4 to 2 out of 10. Cost per pass rose 31.4%. Both losses were Haiku runs. In the calendar chain the model queried a specific date before establishing the service's current date. In the ride-history task it applied a date window before inspecting the available history. These are observations about individual trajectories. They do not identify a causal effect of any one missing description.

In the [second pilot](cue.md), holding the short cue fixed, the draft passed 5/10 with on-demand discovery and 2/10 with pinned signatures. The cheaper pinned version again cost more per success. Both pilots use the same five tasks. Only the first pilot’s original-prompt runs enter the full-split comparison. Neither pilot enters the larger guidance comparisons. The [pilot checkout](https://github.com/krubenok/opencode/commit/f688d59ea4eae0a4dc449a6908f4092900c928db) preserves the implementation for replication.
