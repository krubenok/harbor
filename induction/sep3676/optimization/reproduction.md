# Reproducing the cost experiment

[Design](plan.md) · [Previous SDK study](../sdk-ptc/README.md)

## Recalculate without model access

From this directory, use Python 3.12 and the standard library. These commands read only the redacted CSVs. Keep pilot panels separate because they use the same five tasks.

```sh
for label in pilot cue confirm transfer display; do
  python3 analyze.py "$label.csv" | diff -u "$label.md" -
done
python3 analyze.py confirm.csv transfer.csv
```

`analyze.py` checks completeness, missing or duplicate conditions, revision IDs, cache accounting, the price tier and each cost. The last command pools the two disjoint task groups with one vote per task-model pair. A single session has one task, one model, one SDK revision and one display policy.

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
(cd replay && "$py" "$sdkptc/holdout.py" "$opt/../ptc/selection.csv") | diff -u "$sdkptc/holdout-tasks.csv" -
```

Choose one group at a time. `confirm` runs 144 sessions. `transfer` runs 128, and `display` runs 72. For an exploratory pilot, switch OpenCode to the pilot build **before** starting the group. Use that build only for `pilot` and `cue`, 40 sessions each. These require the older up-front display option.

```sh
label=confirm
scope=pilot
selection="$sdkptc/holdout-tasks.csv"
workers=4
case "$label" in
  confirm) views="search guide" ;;
  transfer) views="search guide"; selection="$opt/transfer-tasks.csv" ;;
  display) views="guide rows"; scope=typed ;;
  pilot) views="search stubs"; selection="$opt/../ptc/selection.csv" ;;
  cue) views="guide both"; selection="$opt/../ptc/selection.csv"; workers=3 ;;
  *) exit 1 ;;
esac
case "$label" in
  pilot|cue) git -C opencode checkout f688d59ea4eae0a4dc449a6908f4092900c928db ;;
  *) git -C opencode checkout cf8e1562f6682ad4629078645b720a263bf94203 ;;
esac
for view in $views; do
  dir="op-$label-$view"
  mkdir "$dir"
  mkdir "$dir/expanded"
  for item in I-PTC .venv node_modules; do
    ln -s "$root/replay/$item" "$dir/$item"
  done
  cp "$sdkptc"/*.py "$sdkptc"/*.mjs "$opt/../ptc/ptcadapter.py" "$dir/expanded/"
  cp "$selection" "$dir/expanded/selection.csv"
done
unset SEP3676_BASELINE
"$py" -B "$opt/run.py" "$label" --dry-run
(cd "op-$label-${views%% *}" && "$py" -B expanded/preflight.py)
```

The preflight checks a read and a rejected call on both protocols, without inference. Sign in once to the isolated profile. If the catalog check cannot find both models, stop. Do not substitute other models in the comparison.

```sh
export HOME="$root/home" OPENCODE_DISABLE_MODELS_FETCH=1
mkdir -p "$HOME"
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
"$py" -Bu "$opt/run.py" "$label" --workers "$workers"
```

The experiments use [the same task suffix and model IDs](../sdk-ptc/trial.py), [real SDK gateway](../sdk-ptc/gateway.mjs) and [unchanged grader](../ptc/ptcadapter.py). Both arms use `full_codemode,codemode_repl`. The runner clears inherited OpenCode flags, enables only the assigned options and limits task permissions. The control uses the July 2026 revision, which already supports structured arrays. The same handler serves both versions. Models are stochastic, upstream service routing and cache state can change, and the simulator runs with OpenCode's current date.

## Local verification and redaction

Run these commands from the same private directory with the same profile and variables. `metrics.py` reconciles CLI events with the local session database. `verify.py` checks every SDK request, response, negotiated revision and successful call against the simulator. `export.py` checks the actual catalog, computes per-step prices against the pinned snapshot and OpenCode's recorded cost, then exports only the listed fields. `display` uses the typed-only verifier scope. Keep unsuccessful grades, error recoveries and zero-call stops.

```sh
for view in $views; do
  (
    cd "op-$label-$view"
    "$py" -B expanded/metrics.py
    "$py" -B expanded/verify.py "$scope"
  )
done
"$py" -B "$opt/export.py" "$label" > "$label.csv"
"$py" -B "$opt/analyze.py" "$label.csv" > "$label.md"
```

To reproduce the fixed catalog diagnostic, finish the pilot, confirm and transfer groups first. For the original multi-API catalogs alone, omit the last glob. Discovery uses the same tools in both Code Mode runtimes and requests the entire namespace once. It compares UTF-8 byte lengths of the full search object and the array of signatures for identical tool paths. It never executes a model-generated program or calls an external service.

```sh
(
  cd opencode/packages/core
  bun - "$root"/op-pilot-search/expanded/runs/*-6-typed.private \
        "$root"/op-confirm-search/expanded/runs/*-6-typed.private \
        "$root"/op-transfer-search/expanded/runs/*-6-typed.private < "$opt/discovery.mjs"
) > discovery.csv
```

For a separate identity check on every successful result, run the [fixed-value replay](../sdk-ptc/replay-values.mjs) from each experiment directory. The command below exercises the draft, released structured results with matching text and released results with a short acknowledgement. It asserts deep equality for each value and records byte sizes. This step requires no inference.

```sh
for view in $views; do
  (cd "op-$label-$view" && node expanded/replay-values.mjs expanded/runs/*.private)
done
```

After replaying all five groups, summarize the size counters without exporting any tool payloads.

```sh
"$py" -B "$opt/fidelity.py" pilot cue confirm transfer display > fidelity.csv
```
