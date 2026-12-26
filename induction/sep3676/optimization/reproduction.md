# Reproducing the cost experiment

[Design](plan.md) · [Previous SDK study](../sdk-ptc/README.md)

## Recalculate without model access

From this directory, use Python 3.12 and the standard library. These commands read only the redacted CSVs. Keep pilot panels separate because they use the same five tasks.

```sh
python3 check.py
python3 analyze.py confirm.csv transfer.csv | diff -u pooled.md -
python3 analyze.py paging.csv fresh.csv | diff -u revised.md -
python3 defaults.py | diff -u defaults.md -
python3 analyze.py records.csv | diff -u records.md -
```

`check.py` verifies the assigned tasks, order, protocol, models, catalog sizes and successful call counts, then regenerates each table in memory. `analyze.py` checks missing or duplicate conditions, revision IDs, cache accounting, the price tier and each cost. The two `analyze.py` commands pool disjoint task groups within an experiment, giving one vote to each task-model pair. [defaults.py](defaults.py) combines only the original-prompt sessions for all 100 main tasks. The original instructions include the same short task suffix in both arms. The `paging` repeats appear separately as a sensitivity check. `check.py` also compares repeated controls on the same 18 multi-API tasks. It counts changed grades, computes the change in total cost and reports the median absolute per-pair cost change relative to the first run. A single session has one task, one model, one negotiated protocol revision and one display policy. Both protocol revisions run on the same SDK commit.

## Fresh live runs

These commands consume GitHub Copilot quota. Use a new private directory with the current Harbor checkout named `harbor`. Run from **its parent**, using Linux, Node 24.22.3, Bun 1.4.4, pnpm 10.26.1, Python 3.12.14 and uv. The runner starts a new loopback SDK server and simulator for every session. Keep the entire live workspace private. Raw traces contain prompts, results, tool arguments and identifiers. The OpenCode home also contains credentials.

```sh
set -eu
umask 077
root="$PWD"
opt="$root/harbor/induction/sep3676/optimization"
sdkptc="$opt/../sdk-ptc"
git clone https://github.com/krubenok/typescript-sdk.git sdk
git -C sdk checkout c49337bc33cfa7f6685fb7f3409a3e35b065e60a
git clone --branch sep/3676-toolathlon https://github.com/krubenok/opencode.git opencode
git -C opencode checkout cf8e1562f6682ad4629078645b720a263bf94203
(cd sdk && pnpm install --frozen-lockfile)
(cd opencode && bun install --frozen-lockfile --ignore-scripts)
opencode/script/sep3676/prepare.sh "$root/sdk"
(cd opencode/packages/core && bun test ../../script/sep3676/typed-result.test.mjs)
mkdir -p replay/node_modules
ln -s "$root/opencode/node_modules/@sep3676" replay/node_modules/@sep3676
git clone https://github.com/HuanzhiMao/I-PTC.git replay/I-PTC
git -C replay/I-PTC checkout fa4462e5ad1ea3cde2011aaf6396de5d76da4489
uv venv --python 3.12 replay/.venv
uv pip install --python replay/.venv/bin/python -r "$opt/../ptc/requirements.txt"
py="$root/replay/.venv/bin/python"
"$py" "$opt/transfer.py" | diff -u "$opt/transfer-tasks.csv" -
"$py" "$opt/transfer.py" --fresh | diff -u "$opt/fresh-tasks.csv" -
"$py" "$opt/remaining.py" | diff -u "$opt/complete-tasks.csv" -
"$py" "$opt/records.py" | diff -u "$opt/records-tasks.csv" -
(cd replay && "$py" "$sdkptc/holdout.py" "$opt/../ptc/selection.csv") | diff -u "$sdkptc/holdout-tasks.csv" -
```

Choose one group at a time. `confirm` runs 144 sessions. `transfer` runs 128, and `display` runs 72. For an exploratory pilot, switch OpenCode to the pilot build **before** starting the group. Use that build only for `pilot` and `cue`, 40 sessions each. These require the older up-front display option. The pagination follow-up uses `paging` for the regression panel (144 sessions) and `fresh` for new tasks (88). The two instructions use the same flag on different OpenCode commits. The `complete` group adds 200 sessions on the remaining 50 tasks with the original instructions only. The separate `records` group uses the original instructions and four new runs per task and model (232 sessions) with a change to list item declarations on the server.

```sh
label=confirm
scope=pilot
selection="$sdkptc/holdout-tasks.csv"
workers=4
case "$label" in
  confirm) views="search guide" ;;
  transfer) views="search guide"; selection="$opt/transfer-tasks.csv" ;;
  display) views="guide rows"; scope=typed; workers=2 ;;
  paging) views="search pages" ;;
  fresh) views="search pages"; selection="$opt/fresh-tasks.csv" ;;
  complete) views="search"; selection="$opt/complete-tasks.csv" ;;
  records) views="search items"; selection="$opt/records-tasks.csv" ;;
  pilot) views="search stubs"; selection="$opt/../ptc/selection.csv" ;;
  cue) views="guide both"; selection="$opt/../ptc/selection.csv"; workers=3 ;;
  *) exit 1 ;;
esac
case "$label" in
  pilot|cue) git -C opencode checkout f688d59ea4eae0a4dc449a6908f4092900c928db ;;
  paging|fresh|complete|records) git -C opencode checkout 28153dc04778d0800650e44919ad716dbb36e969 ;;
  *) git -C opencode checkout cf8e1562f6682ad4629078645b720a263bf94203 ;;
esac
for view in $views; do
  dir="op-$label-$view"
  mkdir "$dir"
  mkdir "$dir/expanded"
  for item in I-PTC .venv node_modules; do
    ln -s "$root/replay/$item" "$dir/$item"
  done
  cp "$sdkptc"/*.py "$sdkptc"/*.mjs "$dir/expanded/"
  if [ "$view" = items ]; then
    mkdir "$dir/expanded/ptc"
    cp "$opt/../ptc/ptcadapter.py" "$dir/expanded/ptc/"
    cp "$opt/records.py" "$dir/expanded/"
    cp "$opt/item_server.py" "$dir/expanded/ptcadapter.py"
  else
    cp "$opt/../ptc/ptcadapter.py" "$dir/expanded/"
  fi
  cp "$selection" "$dir/expanded/selection.csv"
done
unset SEP3676_BASELINE
"$py" -B "$opt/run.py" "$label" --dry-run
(cd "op-$label-${views%% *}" && "$py" -B expanded/preflight.py)
if [ "$label" = records ]; then
  (cd op-records-items && "$py" -B expanded/preflight.py)
fi
```

The preflight checks a read and a rejected call on both protocols, without inference. For `records`, exercise both server adapters. The [item adapter](item_server.py) only changes `outputSchema` for the methods in [records.py](records.py). The two servers share the upstream simulator and grader. Sign in once to the isolated profile. If the catalog check cannot find both models, stop. Do not substitute other models in the comparison.

```sh
export HOME="$root/home" OPENCODE_DISABLE_MODELS_FETCH=1
mkdir -p "$HOME"
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
"$py" -Bu "$opt/run.py" "$label" --workers "$workers"
```

The `display` group used the two free workers as the last two long-running `transfer` pairs finished, keeping at most four live sessions at once. Wall times can depend on other jobs on the machine. They are diagnostic only.

The experiments use [the same task suffix and model IDs](../sdk-ptc/trial.py), [real SDK gateway](../sdk-ptc/gateway.mjs) and [unchanged grader](../ptc/ptcadapter.py). Both arms use `full_codemode,codemode_repl`. The runner clears inherited OpenCode flags, enables only the assigned options and limits task permissions. The control uses the July 2026 revision, which already supports structured arrays. The same handler serves both versions. Models are stochastic, upstream service routing and cache state can change, and the simulator runs with OpenCode's current date.

## Local verification and redaction

Run these commands from the same private directory with the same profile and variables. `metrics.py` reconciles CLI events with the local session database, with a separate path for [interrupted CLI runs](#wall-clock-cutoffs). `verify.py` checks every SDK request, response, negotiated revision and successful call against the simulator. `export.py` checks the actual catalog, computes per-step prices against the pinned snapshot and OpenCode's recorded cost, then exports only the listed fields. `display` uses the typed-only verifier scope. For each compact display, [rows.mjs](rows.mjs) expands each table, matches tool names and arguments to SDK replies, and uses the real OpenCode renderer to reconstruct the displayed JSON. Only counts and UTF-8 byte sizes are exported. Keep unsuccessful grades, error recoveries and zero-call stops.

```sh
for view in $views; do
  (
    cd "op-$label-$view"
    "$py" -B expanded/metrics.py
    "$py" -B expanded/verify.py "$scope" --background-repeats
  )
done
"$py" -B "$opt/export.py" "$label" > "$label.csv"
"$py" -B "$opt/analyze.py" "$label.csv" > "$label.md"
```

In `records`, the exporter checks every offered catalog against the original server for the same task. The only permitted difference is the specified item declarations. `list_attempts` and `detail_attempts` count calls to the affected methods on the gateway, including failures. `listed_records` counts the number of records in successful list calls. A column named `changed_tools` records how many declarations differ between the two versions of the catalog. The exporter invokes [the actual OpenCode search runtime](discovery.mjs) on both catalogs. `signature_delta_chars` measures the additional characters for one copy of each changed signature. `visible_tools` counts distinct changed tools whose exact assigned signature appeared as plain or JSON-escaped text in a cell that called search. This can miss a partial or reformatted signature. It does not tell us if a model relied on that text.

We added a diagnostic for repeated data after starting the server comparison. `completed_details` counts successful detail lookups. `matching_details` counts how many return exactly the same JSON record as an item in any earlier successful list result for that detail method in the same session. The exporter uses the [gateway's snapshots](../sdk-ptc/gateway.py) in simulator order and sorts object keys. It checks the entire record, including nested values. Two identical reads may run concurrently or be necessary to check for changes. This count does not estimate how many calls an application could safely remove.

An `empty_catalog` flag records a successful SDK discovery with no tools in the initial Code Mode prompt. The exporter only accepts this exception for a failed, single-step run with no cells or calls. Each other session must have the same initial and final catalog and match its peers' catalog for the same task and display settings.

To reproduce the fixed catalog diagnostic, finish the pilot, confirm, transfer, fresh and complete groups first. For the original multi-API catalogs alone, omit the last three globs. Discovery uses the same tools in both Code Mode runtimes. It requests the entire namespace once, then follows all pages with the default search limit. It checks the signatures and each cursor, and compares UTF-8 byte lengths for identical tool paths. The paginated count sums JSON objects with signatures and the next cursor across all pages. It never executes a model-generated program or calls an external service.

```sh
(
  cd opencode/packages/core
  bun - "$root"/op-pilot-search/expanded/runs/*-6-typed.private \
        "$root"/op-confirm-search/expanded/runs/*-6-typed.private \
        "$root"/op-transfer-search/expanded/runs/*-6-typed.private \
        "$root"/op-fresh-search/expanded/runs/*-6-typed.private \
        "$root"/op-complete-search/expanded/runs/*-6-typed.private < "$opt/discovery.mjs"
) > discovery.csv
```

For a separate identity check on every successful result, run the [fixed-value replay](../sdk-ptc/replay-values.mjs) from each experiment directory. The command below exercises the draft, released structured results with matching text and released results with a short acknowledgement. It asserts deep equality for each value and records byte sizes. This step requires no inference.

```sh
for view in $views; do
  (cd "op-$label-$view" && node expanded/replay-values.mjs expanded/runs/*.private)
done
```

After replaying all nine groups, summarize the size counters without exporting any tool payloads. Each row of `fidelity.csv` pools the two models and assigned protocols for one group and display or schema setting. The original comparison uses only the `search` rows from `pilot`, `confirm`, `transfer`, `fresh` and `complete`. The checker verifies counts against the matching session CSVs.

```sh
"$py" -B "$opt/fidelity.py" pilot cue confirm transfer display paging fresh complete records > fidelity.csv
"$py" -B "$opt/cells.py" > cells.csv
```

[cells.py](cells.py) reads only original-prompt sessions in the full-split comparison. It matches completed `gw` calls to the SDK ledger by name, arguments and multiplicity. Each row covers one cell with at least two completed calls. The value size is the sum of compact JSON byte sizes for those native values, excluding all envelope fields. The display size counts the UTF-8 text in that cell's Code Mode output. It includes logs and warnings. It excludes any later cells, final answer, prompt and cache reuse.

The `mixed` flag covers cells that also performed search, other operations, interrupted calls or errors. A `variable` flag means the same invocation returned different sizes within a session so we cannot assign the right size with certainty. In that case the zero in `value_bytes` means missing. The table printed by `check.py` uses only cells with neither flag. It checks the full ledger against `multi_call_steps` in the session exports. No cell filter affects grades or token prices.

## Checking record reuse

[The offline check](item_check.py) reads the private original-prompt runs only. It scans root arrays and direct properties whose `items` is just `{"type":"object"}`. It compares observed records to object schemas advertised by other tools belonging to the same service. It checks key equality and JSON Schema validation for every record. An empty list supplies no evidence of the item shape. This diagnostic suggests which server definitions to review. It never changes a schema or infers a declaration from a model response.

The first command uses the 50 tasks that informed the hypothesis. The second includes all 100 tasks. Neither requires inference. The [six declarations](plan.md#reusing-the-record-schema-in-list-results) come from the service implementations.

```sh
"$py" -B "$opt/item_check.py" --initial
"$py" -B "$opt/item_check.py"
```

## SDK conformance

The [independent check](../sdk-ptc/conformance.py) uses the built SDK from this experiment. From the same private parent directory with the SDK packages already built, run the pinned conformance CLI. No model calls are needed.

```sh
git clone https://github.com/krubenok/conformance.git conformance
git -C conformance checkout 88c6513974443e212245c6c72e72e813670a25fc
(cd conformance && npm ci && npm run build)
"$py" -B "$sdkptc/conformance.py" sdk conformance > checks.csv
diff -u "$sdkptc/conformance.csv" checks.csv
```

## Separate spreadsheet display check

The existing [Toolathlon setup](../README.md#reproduce-the-check) also supports a local display check. Use the SDK and OpenCode versions from this experiment, keep the same Toolathlon commit and fixture dependencies, and run from the private parent directory with port 8765 free. No model or Copilot account is needed.

```sh
.venv/bin/python -B -m unittest discover -s harbor/induction/sep3676 -p 'test_*.py'
for constants in 0 1; do
  OPENCODE_SEP3676_ROWS=1 SEP3676_CONSTANTS="$constants" \
    .venv/bin/python -B harbor/induction/sep3676/smoke.py
done
```

The [smoke check](https://github.com/krubenok/opencode/blob/3fb8acc26c1617779b56f6800e296735c894274f/script/sep3676/smoke.mjs) reads the same rectangular range twice in separate runs. The second registration declares the fixture's invariant validation metadata as a schema constant. Each run reconstructs the entire array of records from the compact display and verifies deep equality and the unchanged program value. Character counts here describe one specific display. No token price is inferred from them.

## Background jobs

When a script takes more than two minutes, OpenCode can [move it to the background](https://github.com/krubenok/opencode/blob/cf8e1562f6682ad4629078645b720a263bf94203/packages/core/src/codemode/job.ts#L301-L326). The receipt contains a job ID without a list of calls. A separate completion notice carries the result. The SDK gateway still records each call and its arguments and response.

By default [the verifier](../sdk-ptc/verify.py) requires an individual Code Mode entry for every successful SDK call. The explicit `--background-repeats` option lets a run account for a repeated result when all of the following hold.

- The call repeats the same tool and arguments as a matched foreground call and returns an identical value.
- A background job names the tool in its code. Its ID matches a completion notice in the same session. The number of extra repeats is bounded by the matched foreground count and the number of such jobs.
- There are no interrupted promises or tool errors for this session. Foreground calls and every observed SDK response still reconcile with the simulator.

The redacted `background_repeats` count identifies these calls. The job receipt alone cannot prove which invocation generated a given response. Keep all gateway calls in the totals, and replay all the successful values. Never discard a session or rerun it to eliminate these entries.

## Wall-clock cutoffs

The [trial launcher](../sdk-ptc/trial.py) gives a CLI process 900 seconds. Long-running background programs can outlive the model's final response. If the launcher reports a `TimeoutError`, stop any remaining worker belonging to **that run** and keep its files. A missing CLI log must never trigger a fresh attempt. The runner refuses to overwrite partial runs and skips sessions that have already been graded.

The [recovery script](recover.py) is for interrupted local simulator sessions only. It looks up exactly one OpenCode session by model, task text and start time, checks the duration, and reconstructs the simulator from the recorded gateway calls. It accepts only successful, read-only `get_` and `list_` operations that return identical values. It does not invoke a model or any external tool. For example, the following commands apply to the interrupted released Haiku run in the transfer group. Use them only for a matching unfinished run.

```sh
(
  cd op-transfer-search
  "$py" -B "$opt/recover.py" ptc_grocery_gift_card_0 6 legacy
)
"$py" -Bu "$opt/run.py" "$label" --workers "$workers"
```

A `post_stop_timeout` row uses the final assistant text and recorded tokens from the OpenCode database. The original PTC-Bench verifier evaluates that answer. For a `timeout` without a final stop, the recovery script requires that an empty answer fails. In that case only steps with recorded usage contribute to the estimate, so it is a lower bound. The extra diagnostic table excludes the entire affected task from every condition. Never include a run in the ordinary CLI reconciliation if its log is missing.
