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
