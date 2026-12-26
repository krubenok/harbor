# Evaluation design

We used the five existing pilot tasks to choose one intervention. First we tried showing callable TypeScript signatures for a small typed namespace at the start of a session. Then we tried a short instruction, with and without those up-front signatures. Both pilots used the same five tasks, so their results are exploratory.

We selected the instruction alone for the larger test. It leaves the catalog and the entire result value available to the program. It changes what the model is encouraged to print from discovery and how it inspects the result. It has no service names, tool names, answer formats, dates or grader hints.

> Use typed MCP values directly. For discovery, show only signatures via `(await search(...)).items.map(t => t.signature)`. Check assumptions on a small projection before filtering or acting.

## Comparison

For each task on each model, start four separate OpenCode sessions. The [runner](run.py) rotates the order of the four combinations within groups of four task-model pairs. Each session has a fresh simulator and persistent Code Mode state. The gateway, SDK, model settings, permissions, task text and scorer stay fixed. A model can stop without making a call and still counts. Ordinary failures stay in the data without retries.

| Revision           | Existing instructions | Existing instructions plus cue |
| ------------------ | --------------------- | ------------------------------ |
| Released July 2026 | legacy search         | legacy guide                   |
| SEP-3676           | typed search          | typed guide                    |

The primary comparison is **typed guide vs typed search**. Also compare typed guide with legacy search for the whole change, then with legacy guide to isolate the protocol when both get the same guidance. Every benchmark tool already advertises an output schema on the released revision. This makes the cue usable in the matched control too.

## Samples

- The [18 other multi-API tasks](../sdk-ptc/holdout-tasks.csv) measure performance on longer chains. They were used in the [previous SDK study](../sdk-ptc/report.md), and we examined their old traces before the pilots. They are outside this round's tuning panel.
- The [16 single-API tasks](transfer-tasks.csv) test transfer to smaller catalogs. The [selection script](transfer.py) samples up to two tasks per service, using only task IDs and the list of APIs in the upstream main split. Selection precedes model runs. All nine services are represented.
- Use Haiku 5.5 and GPT-6.1 Terra through GitHub Copilot in both samples. Report each model and sample separately. Neither pilot counts towards the larger result.

## Decision

Prefer lower total spend at the same or better observed pass count. Check cost per pass including failed attempts and report the same-task cost on pairs where both succeeded. Check model differences, early stops, cached input pricing and the effect of large individual tasks. Treat a fall in passes, or cost savings driven by abandoning work early, as a reason to keep the change experimental. Keep the instruction optional even when point estimates improve. A single run per cell cannot establish reliability or equivalence.

The primary price calculation uses measured cache reads and writes, visible output and reasoning at the pinned API rates. Sensitivity checks charge writes at ordinary input rates and then remove all cache discounts. Task-level resampling keeps each pair of models and all four conditions together. Report the central 95% of 10,000 draws with replacement using seed 3676. These intervals measure sensitivity to task mix and omit run-to-run variance.

## Separate test of typed result display

We added this comparison after planning the discovery experiment. It keeps the draft, short cue and SDK fixed across 36 more matched pairs on the same 18 multi-API tasks. Randomize the order of fresh control and treatment sessions within each pair with seed 18380. The [existing renderer](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/codemode/typed-rows.ts) may show a validated, unchanged array of records as columns and rows when the program explicitly emits it and the conversion saves space. Only the treatment enables it. The program always retains the original array.

Count all assigned sessions, including ones where the display never changes. Count actual displays separately. Do not pool these sessions with the discovery comparisons or select tasks based on which ones triggered the renderer.

## Follow-up with pagination

We added this test after examining the [multi-API result](confirm.md). The draft cue reduced spend but also reduced passes. The original example kept only the signatures and dropped `next`. In cells containing search, the draft showed a JSON `next` key in 39 of 60 with the original instructions and 1 of 65 with the cue. Some failures involved missing tools or ambiguity between tools. These observations suggested a second instruction.

> Use typed MCP values directly. For `r = await search(...)`, show `({signatures: r.items.map(t => t.signature), next: r.next})`. Follow `next` for missing tools. Read descriptions when signatures are ambiguous. Check a small sample before filtering or acting.

Run the four conditions again, replacing `guide` with `pages`. Keep both released and draft controls, with a new session for every condition. Use the same models, analysis and decision rule. Check whether cells still display a cursor when an unfiltered search has more tools available. There is no requirement to print a cursor that the program already follows.

- **Regression panel** uses the same 18 multi-API tasks. Seed 22056 governs session order. These tasks informed the revision.
- **New tasks** use [11 single-API tasks](fresh-tasks.csv) from the six services with unused tasks. The selection excludes the original 16, then samples up to two per service with seed 22056. Seed 25732 governs session order.

Report both panels separately. Combine them only for the overall comparison of this revision against its own simultaneous controls. Do not use the two experiments as a paired comparison of instructions. They ran at different times and the single-API panels cover different tasks.

## Default behavior on the entire main split

After trying both instructions on the multi-API tasks, we decided to complete the comparison without any extra instruction. This analysis is exploratory. It uses the **first** pair of original-prompt sessions on each task and model, whether the grade changed or stayed the same. Keep only `legacy search` and `typed search`. Do not pool treatments or count a repeated control as a new task.

- Use the original five pilot tasks, 18 from `confirm`, 16 from `transfer` and 11 from `fresh`. Together they cover all 23 multi-API tasks and 27 single-API tasks.
- [Select the remaining tasks](remaining.py) by subtracting those 50 IDs from the upstream main split. Run all [50 remaining single-API tasks](complete-tasks.csv) in source order. Use separate full Code Mode sessions on both SDK revisions and both models. Seed 29408 balances which revision goes first. This adds 200 sessions, for 400 in this comparison.
- Report all 100 tasks, each model, the two API-count groups, and the 50 new tasks on their own. Use the same price estimates, grade counts and task-level intervals as above. Include failures and interrupted sessions. Check sensitivity to removing whole tasks with trace exceptions and to replacing the 18 original `confirm` pairs per model with their `paging` repeats.

The remaining 50 tasks cover five services. They check previously unused task IDs. None is a long multi-service chain. The runs span several experimental rounds. No new prompt, tool, or SDK changes enter this comparison.

## Reusing the record schema in list results

While the full-split comparison was under way we noticed that some programs called a detail tool once per item. An array declared as a list of objects hides which fields each item already supplies. In the first 50 tasks, a separate check of all 200 original-prompt sessions found five fields whose observed items each had the same keys and types as a detail tool in the same service. We checked the [calendar](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/multi_turn_eval/func_source_code/personal_calendar_api.py#L95-L158) and [track](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/multi_turn_eval/func_source_code/spotify_api.py#L53-L245) implementations. Six methods return the records backing their detail tools, including a recommendation method with no observed items in that sample.

Test the [server declaration](records.py) on every one of the [29 main tasks](records-tasks.csv) exposing either service, even if the program never calls the affected tools. This is an exploratory study of a server authoring practice. We used earlier traces to identify the question. The results cannot serve as a held-out replication.

- For `get_events` and `get_events_range`, copy the event detail schema into `events.items`. For track search, playlist details, recent tracks and recommendations, copy the track detail schema into `tracks.items`. Preserve optional fields. Leave playlist collections that contain track IDs alone. These are source-defined contracts, with no type inferred from live values at runtime.
- Run four fresh sessions per task and model (232 total). Both released and draft servers use the original (`search`) and more specific (`items`) schema. Use seed 33084 for order. Keep the same handler, revision settings, public SDK, OpenCode build, original instructions, scorer and data. No up-front signatures or compact rows.
- The primary comparison is `typed items` versus `typed search`. Apply the same decision rule and price checks as before. Report the released change and both matched protocol comparisons to distinguish the effect of describing items from the effect of the protocol. Count all calls, including failures, and the number of calls to the affected list and detail methods separately. A drop in detail calls may represent a different path through the tools. It cannot establish lower inference spend on its own.

Keep this study separate from the 400-session comparison of the original definitions. Do not use the new runs to replace any of its results.
