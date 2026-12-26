# SEP-3676 in OpenCode with the TypeScript SDK

[Findings](report.md) · [Five-task panel](panel.md) · [Held-out tasks](holdout.md) · [All tasks on Haiku and Terra](all-tasks.md) · [Conformance checks](conformance.csv) · [Proposal](https://github.com/krubenok/modelcontextprotocol/blob/ebe4380dec4d26226627a25a6666dd9fc0134c7a/seps/3676-unified-typed-tool-results.md)

The [follow-up experiments](../optimization/README.md) compare short discovery guidance, up-front signatures and schema-aware row display at estimated direct API prices. The results below use the original instructions.

Both arms use the same [SDK commit](https://github.com/krubenok/typescript-sdk/commit/2570b9600a2f377e7e260099c21515905355fba8), [OpenCode build](https://github.com/krubenok/opencode/commit/2cfe2e50f99b2249684c04091a1b37a0f69250ec), full persistent Code Mode and GitHub Copilot. Both expose native structured values to programs. The experiment compares two ways to carry and consume those values.

| Component          | Released control                                    | Proposal                                                                       |
| ------------------ | --------------------------------------------------- | ------------------------------------------------------------------------------ |
| Selected revision  | `2026-07-28`                                        | `draft-sep-3676`                                                               |
| Client             | `Client.callTool` with a discovered definition      | `Client.callToolValueWithSchema` with the same definition                      |
| Server wire result | `content` plus `structuredContent`                  | `result` plus `resultSchema`                                                   |
| Code Mode          | Uses the structured value, processes content blocks | Uses the verified value, retains the runtime schema and defers text generation |

The draft tag is experimental. The control already supports non-object structured results. The [original comparison](../ptc/README.md) used the 2025 protocol, wrapped non-object results and used a different client adapter. Keep the datasets separate.

## Recalculate offline

The published tables require only Python 3.12. Run from this directory. The score files contain session metrics and failed grader check names. The size files contain the type and byte counts for each successful value. No prompts, model outputs, credentials, session IDs or tool payloads are required.

```sh
python3 compare.py
python3 compare.py panel.csv panel-sizes.csv
python3 compare.py holdout.csv holdout-sizes.csv
python3 compare.py panel.csv panel-sizes.csv holdout.csv holdout-sizes.csv
```

The first command reproduces the summary tables in [the findings](report.md). The last command includes only models shared across both cohorts. It reuses the same sessions.

Each model-task combination runs once per arm with fresh simulator state and a fresh OpenCode session. [The five original tasks](../ptc/selection.csv) use one task per multi-API family. The [18 held-out IDs](holdout-tasks.csv) are every other multi-API task in the pinned main split, in dataset order. The second cohort uses only Haiku and Terra. Arm order uses Python's `random.Random(3676)` for each cohort. There is no task-specific prompt, scoring override or result-based retry. Both arms receive the same instruction to reuse values in Code Mode. The optional row renderer and additional typed-result prompt are off.

[The Python adapter](../ptc/ptcadapter.py) derives schemas from the benchmark's documented return types. It maps dict, list and float to object, array and number. Two nullable fields, rating and estimated_wait_minutes, accept null. The upstream simulator and verifier are unmodified. [The local gateway](gateway.mjs) registers those definitions with `McpServer.registerTypedTool` through `createMcpHandler`. It observes the SDK's real HTTP replies and verifies version, discovery, schemas, error shapes and result fields. Python supplies the simulator state. OpenCode uses the SDK's `StreamableHTTPClientTransport` against a loopback endpoint. The simulator does not contact real payment, delivery or calendar services.

## Prepare the live experiment

Use Linux with Node 24.22.3, Bun 1.4.4, pnpm 10.26.1, Python 3.12.14 and uv. Start with this Harbor checkout named `harbor` and run from its parent. Keep both replay directories and the private OpenCode profile outside the checkout.

```sh
set -eu
umask 077
root="$PWD"
study="$root/harbor/induction/sep3676/sdk-ptc"
git clone https://github.com/krubenok/typescript-sdk.git sdk
git -C sdk checkout 2570b9600a2f377e7e260099c21515905355fba8
git clone https://github.com/krubenok/opencode.git opencode
git -C opencode checkout 2cfe2e50f99b2249684c04091a1b37a0f69250ec
(cd sdk && pnpm install --frozen-lockfile)
(cd opencode && bun install --frozen-lockfile --ignore-scripts)
opencode/script/sep3676/prepare.sh "$root/sdk"
(cd opencode/packages/core && bun test ../../script/sep3676/typed-result.test.mjs)
mkdir -p replay/expanded replay/node_modules replay-holdout/expanded
ln -s "$root/opencode/node_modules/@sep3676" replay/node_modules/@sep3676
git clone https://github.com/HuanzhiMao/I-PTC.git replay/I-PTC
git -C replay/I-PTC checkout fa4462e5ad1ea3cde2011aaf6396de5d76da4489
uv venv --python 3.12 replay/.venv
uv pip install --python replay/.venv/bin/python -r "$study/../ptc/requirements.txt"
for item in I-PTC .venv node_modules; do
  ln -s "$root/replay/$item" "replay-holdout/$item"
done
for cohort in replay replay-holdout; do
  cp "$study"/*.py "$study"/*.mjs "$study/../ptc/ptcadapter.py" "$cohort/expanded/"
done
cp "$study/../ptc/selection.csv" replay/expanded/
(cd replay-holdout && .venv/bin/python -B expanded/holdout.py ../replay/expanded/selection.csv >expanded/selection.csv)
cmp "$study/holdout-tasks.csv" replay-holdout/expanded/selection.csv
for cohort in replay replay-holdout; do
  (cd "$cohort" && .venv/bin/python -B expanded/preflight.py)
done
```

The preflight checks discovery, matching successful values and rejected arguments on all 23 tasks without model inference. To check the 2025 wrapper separately, use `SEP3676_BASELINE=2025-11-25 .venv/bin/python -B expanded/preflight.py` in the five-task replay directory. Use a separate empty directory for any trials against that revision.

## Check both SDK endpoints without inference

The [conformance runner](conformance.py) exercises the public client and server separately against the independent CLI. It fails on any missing check, warning or error, and confirms that wire messages were validated. After preparing the SDK, run these commands from the same parent directory.

```sh
git clone https://github.com/krubenok/conformance.git conformance
git -C conformance checkout 88c6513974443e212245c6c72e72e813670a25fc
(cd conformance && npm ci && npm run build)
python3 "$study/conformance.py" sdk conformance >checks.csv
cmp "$study/conformance.csv" checks.csv
```

### Test an isolated install of the packages

The [packaging check](consumer.mjs) loads the public exports as ES modules and CommonJS. It runs the same handler through opt-in, negotiation and legacy fallback. Clients with no explicit protocol settings default to 2025. Enabling typed results turns on automatic negotiation. A released client can also explicitly enable auto negotiation without using the draft.

This uses the [SDK PR after the test and documentation fixes](https://github.com/krubenok/typescript-sdk/commit/c49337bc33cfa7f6685fb7f3409a3e35b065e60a). Run from the same parent directory. Keep this separate from the checkout for the model runs.

```sh
mkdir sdk-pr tarballs consumer
git -C sdk archive c49337bc33cfa7f6685fb7f3409a3e35b065e60a | tar -x -C sdk-pr
(cd sdk-pr && pnpm install --frozen-lockfile --ignore-scripts)
for pkg in core client server; do
  (cd "sdk-pr/packages/$pkg" && pnpm pack --pack-destination "$root/tarballs")
done
cp "$study/consumer.mjs" consumer/
(
  cd consumer
  printf '{"name":"typed-tools-probe","private":true,"type":"module"}\n' >package.json
  pnpm add --ignore-scripts ../tarballs/*.tgz zod@4.3.6
  node consumer.mjs
  pnpm add -D --ignore-scripts tsx@4.21.0 @types/node@24 typescript@5.9.3
  fixtures=test/integration/test/__fixtures__
  mkdir -p "$fixtures"
  cp "../sdk-pr/$fixtures"/typed*.ts "$fixtures/"
  pnpm exec tsc --strict --noEmit --module ESNext --moduleResolution Bundler --target ES2023 "$fixtures"/typed*.ts
  python3 "$study/conformance.py" "$PWD" "$root/conformance" >checks.csv
  cmp "$study/conformance.csv" checks.csv
)
```

## Run with Copilot

These commands consume Copilot quota. Login once in the private profile. Use a separate profile and empty replay directories for an independent replication. Model availability and answers can change over time. A missing model must not trigger substitution.

```sh
export HOME="$root/home" OPENCODE_DISABLE_MODELS_FETCH=1
mkdir -p "$HOME"
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
(cd replay && .venv/bin/python -Bu expanded/batch.py pilot)
(cd replay-holdout && .venv/bin/python -Bu expanded/batch.py pilot)
(cd replay && .venv/bin/python -Bu expanded/batch.py rest)
```

The first command after the account check runs 20 Haiku and Terra sessions. The second runs 72 held-out sessions with the same two models. The last adds six models on the five original tasks, for 60 more sessions. The runner allows four pairs in flight and sets a 15-minute deadline per session. It skips completed records on resume. Keep failures and inspect infrastructure errors before attempting recovery.

## Audit and replay fixed values

Run these steps with the same private OpenCode profile. The local SQLite database is opened read-only. `metrics.py` matches model, provider, session status, step counters and persistent REPL state. `verify.py` checks the complete set of pairs, tool names, successful arguments and outcomes against SDK observations. It distinguishes local rejection of invalid arguments and interrupted JavaScript promises from server errors. A promise can be interrupted with or without a recorded MCP reply. A model can stop after discovery. Such responses keep their original token use and grade even if the model never executes a cell.

```sh
for cohort in replay replay-holdout; do
  scope=all
  if [ "$cohort" = replay-holdout ]; then scope=pilot; fi
  (
    cd "$cohort"
    .venv/bin/python -B expanded/metrics.py
    .venv/bin/python -B expanded/verify.py "$scope"
    node expanded/replay-values.mjs expanded/runs/*.private
    .venv/bin/python -B expanded/export_sizes.py
    .venv/bin/python -B expanded/compare.py expanded/verified.csv expanded/sizes.csv
  )
done
```

For only the original two-model pilot, run the audit in `replay` with `scope=pilot` before adding the six other models.

The [fixed-value replay](replay-values.mjs) feeds each successful simulator value and its original arguments to the same SDK on both revisions in memory. It checks deep equality at the client and counts the encoded HTTP response body for each `tools/call`, including JSON-RPC and stream framing. It does not count HTTP headers, requests, discovery, error replies, compression or model tokens. The distribution reflects the tools used by both arms. It cannot predict bandwidth for an arbitrary tool catalog.

The extra `released_short_text_bytes` column comes from a third offline encoding. It supplies `legacyContent: () => [{ type: "text", text: "OK" }]` to the same released tools. The SDK [adds a serialized fallback](https://github.com/krubenok/typescript-sdk/blob/2570b9600a2f377e7e260099c21515905355fba8/packages/core-internal/src/wire/textFallback.ts) to arrays and primitives when no text is present. An explicit two-character acknowledgment avoids this behavior. A text-only consumer loses the content of the result under this policy. There were no live runs with this setting.

Keep all raw data private. Copy only `verified.csv` and `sizes.csv` after review. For the independent conformance checks see the [SDK instructions](https://github.com/krubenok/typescript-sdk/tree/2570b9600a2f377e7e260099c21515905355fba8/packages/server/test/typed-results) and [requirement manifest](https://github.com/krubenok/conformance/blob/88c6513974443e212245c6c72e72e813670a25fc/src/seps/sep-3676.yaml).
