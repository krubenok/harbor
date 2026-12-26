# SEP-3676 · OpenCode and Toolathlon

For measured inference cost and task success in OpenCode, see the [paired PTC-Bench experiments](optimization/README.md).

The first check exercises the existing sales-accounting fixture and three real MCP servers. It runs the OpenCode adapter under Bun using the public SDK, without a model or the Harbor job runner. This smoke test checks integration only. See the [paired SDK comparison](sdk-ptc/README.md) for live PTC-Bench runs.

## Reproduce the check

Use Node 24, Bun 1.4.4, Python 3.12, uv, pnpm 10.26.1 and an unused loopback port 8765. Start in a directory containing the modified harbor and opencode branches, named exactly as below. Their bases are induction-ai/harbor at 9a3cbee160e9340ce0f244626c0aa74ca6e76232 and anomalyco/opencode at 1df3dca34ca83a4894fb6c1bf90c84ebbb2cf3ac. For a patch distribution, clone each base and apply its matching patch with git am.

```sh
git clone https://github.com/induction-ai/Toolathlon.git toolathlon
git -C toolathlon checkout 0bddb3d93ff48c2d5c436e480f5a8441267ef004
git clone https://github.com/krubenok/typescript-sdk.git sdk
git -C sdk checkout 2570b9600a2f377e7e260099c21515905355fba8
git -C opencode checkout 2cfe2e50f99b2249684c04091a1b37a0f69250ec
(cd sdk && pnpm install --frozen-lockfile)
(cd opencode && bun install --frozen-lockfile --ignore-scripts)
opencode/script/sep3676/prepare.sh "$PWD/sdk"
uv venv --python 3.12 .venv
uv pip install -r harbor/induction/sep3676/requirements.txt
mkdir -p fixtures
cp harbor/induction/sep3676/fixtures/package*.json fixtures/
npm ci --prefix fixtures
.venv/bin/python -B -m unittest discover -s harbor/induction/sep3676 -p 'test_*.py'
.venv/bin/python -B harbor/induction/sep3676/smoke.py
```

The smoke test creates a disposable copy of the workbook and memory graph. It expects 41 remote tools, 15 graph entities and four cells. It checks chained memory calls, lists files, writes a value from Memory into the copied workbook and reads it back. It also checks rejected arguments, local rejection of unknown tool names, and exact preservation of a JSON-looking string as it passes from a file into an Excel cell. No inference credentials are needed. The smoke registry omits Harbor auxiliary tools.

The published filesystem fixture uses a draft-07 dialect tag on eleven inputs. The gateway converts the subset shared with JSON Schema 2020-12 and refuses unknown draft-07 keywords. The SDK validates the declared input dialect before sending a call.

## Earlier Toolathlon experiments

The remaining sections document the [earlier gateway and adapter](https://github.com/krubenok/harbor/tree/1a1f8efbcaa2737d80d8251a818e05643dfdc0aa/induction/sep3676). Use the OpenCode and SDK revisions linked there to repeat those trials.

### Typed Code Mode calls

The typed adapter prepares validators on discovery and reuses them while the advertised schema stays unchanged. Each discovery schema has an isolated cache for its most recent runtime schema. An ordinary Code Mode call returns the native value. A direct call still has a text view. Search renders compact return types and documents the optional second argument on dynamic and union results.

To keep a runtime schema alongside the original result across REPL cells, pass the host-only option on the call that produces the value.

```js
const saved = await tools.gw["excel-read_data_from_excel"](
  { filepath, sheet_name, end_cell: "B2" },
  { withSchema: true },
)
```

A later cell can inspect `saved.resultSchema` or pass `saved.result` to another tool. The schema describes the original response. It does not track subsequent edits, and the client never forwards this option to the server. No prompt changes or optional rendering flags are required. Run `node --test opencode/script/sep3676/typed-result.test.mjs` after preparing the SDK bundle.

## Integration boundary

The upstream tools still speak legacy MCP. The gateway is the SEP server seen by OpenCode. It explicitly maps six Memory operations and one Excel range read from documented serialized results. Empty Excel ranges use the string branch. Other tools default to strings and unsupported structured values fail closed. This is a single-page text and record profile. Audit the remaining operations before scoring, including backend errors encoded as ordinary text.

For the Harbor integration, rebuild the sales-accounting environment including the gateway changes. Set SEP3676=1 in the gateway environment. Prepare the SDK bundle before building the OpenCode branch. Ensure Harbor uses that build instead of installing the latest CLI. Set the Harbor agent option sep3676=true (OPENCODE_SEP3676=1 in the agent process) for typed discovery and invocation. Leave it unset for the control. Only gw at http://127.0.0.1:8765/sse is eligible by default. The local pilot sets OPENCODE_SEP3676_PORT to the private loopback port allocated for each run. SSE still establishes the connection. Typed tools use a separate loopback HTTP endpoint and draft-sep-3676 revision. Report this transport difference when measuring latency. No released MCP revision is repurposed.

## GitHub Copilot

Keep OpenCode credentials in a private profile outside task files and exported logs. The patched Harbor adapter uses /run/sep3676 for Copilot only. Provision this as a private, writable, non-exported profile for the runner before any live evaluation. Never commit the credential store. With the prepared OpenCode executable on PATH, run the following in that profile.

```sh
export XDG_DATA_HOME=/run/sep3676/data XDG_STATE_HOME=/run/sep3676/state
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
```

Confirm the exact model IDs against the signed-in catalog. HAIKU_MODEL and TERRA_MODEL allow provider-qualified aliases. Use only Copilot, with the reviewed copilot.json configuration in the run process. The catalog check does not prove inference access. Verify the actual provider, model, effort and agent build in a pilot before scheduling more jobs.

## Remaining qualification

Verify a stock OpenCode Harbor run and the modified build against the original grader. Prevent shell, workspace and network shortcuts around the designated tools. Check direct and Code Mode exposures independently. Compare matched legacy and typed runs on the same task and model. Do not publish raw conversations or credentials.

## Lightweight OpenCode pilot

Use this when the full Harbor task image is too large. The local runner reuses the Toolathlon sales-accounting files, the Harbor instruction, the three pinned stdio servers and the original workbook check. It runs the actual OpenCode source CLI. It omits auxiliary tools, uses loopback HTTP in place of the Harbor SSE transport and adds the temporary workspace path to the instruction. Treat results as an adapted pilot, separate from official benchmark scores.

Check out [OpenCode](https://github.com/krubenok/opencode/tree/sep/3676-toolathlon) and [Harbor](https://github.com/krubenok/harbor/tree/sep/3676-toolathlon) on `sep/3676-toolathlon` and complete the dependency and SDK preparation above. Use a clean private environment with Bun 1.4.4. Run from the common parent. The following checks require no inference.

```sh
(cd opencode && bun install --frozen-lockfile --ignore-scripts --filter opencode --filter @opencode/cli)
.venv/bin/python -B harbor/induction/sep3676/pilot.py --mode direct
.venv/bin/python -B harbor/induction/sep3676/pilot.py --typed --mode code
```

Both checks require a connected gw server and a catalog request exclusively on the expected endpoint. The separate smoke test above exercises calls without an LLM. Catalog checks alone do not demonstrate that a model used Code Mode.

### Live runs

Use a disposable sandbox containing no personal files or unrelated credentials. The lightweight runner does not provide container isolation. Allow GitHub device login and api.githubcopilot.com. Keep one dedicated private profile across authentication and the run. The helpers use the source CLI under packages/cli. Verify the model identifiers in the signed-in account before running. No alternate provider is used.

```sh
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
.venv/bin/python -B harbor/induction/sep3676/pilot.py --typed --mode code --model github-copilot/gpt-6.1-terra
```

The other candidate is `github-copilot/claude-haiku-5.5`. Omit `--typed` for legacy. Use `--mode direct` for direct exposure. Each invocation gets a fresh task workspace. The runner checks that calls reached the expected endpoint and prints counts plus the verifier outcome. Confirm actual model identity and execution mode in private traces before using scores. Avoid uploading the profile, task data or raw logs.

### Paired pilot report

The pilot records model-visible tool names, completion status, individual MCP call names and OpenCode step token counts. It rejects a mismatch between the requested and observed tool route. Code Mode needs the OpenCode permission named `execute`. Setting the MCP server's `codemode` option alone does not enable it.

Use the fixture lockfile. The pinned Filesystem server needs Zod 3 to publish its input properties, including the required directory path. The check fails before inference if that path is absent. Copilot Enterprise accounts may require network access to `api.enterprise.githubcopilot.com`.

To run all eight conditions once, start in the parent folder after authentication. This uses live inference on the signed-in account. Keep the raw logs private.

```bash
set -eu
umask 077
logs=$(mktemp -d)
for condition in terra-typed-code haiku-typed-code terra-legacy-code haiku-legacy-code \
                 haiku-legacy-direct terra-typed-direct haiku-typed-direct terra-legacy-direct
do
  model=gpt-6.1-terra
  if [[ $condition == haiku-* ]]; then model=claude-haiku-5.5; fi
  flags=()
  if [[ $condition == *-typed-* ]]; then flags+=(--typed); fi
  .venv/bin/python -Bu harbor/induction/sep3676/pilot.py "${flags[@]}" \
    --mode "${condition##*-}" --model "github-copilot/$model" > "$logs/$condition"
done
.venv/bin/python harbor/induction/sep3676/summarize.py "$logs"/* > pilot.csv
```

The CSV keeps uncached input, cache reads, cache writes, output and reasoning separate. Each step can read the same earlier tokens again. These counters describe provider-reported usage across turns. They do not measure MCP wire bytes or Copilot billing. Agent tool errors count failed calls visible to OpenCode. A program can handle a backend error internally. Use the original workbook verdict for task success.

### Code Mode qualification

Run `harbor/induction/sep3676/qualify.sh > qualification.csv` for 18 live Copilot sessions across three tasks, two models and three conditions. This runs sequentially and reverses condition order for the second model. A failed task grade is recorded. A harness error stops the batch.

Use Haiku 5.5 and GPT-6.1 Terra first. Reserve Sonnet and Sol for confirmation after the grader, routing and trace checks are reliable. Compare the same model and task with and without `--guidance` on `--typed --mode code`. This optional prompt asks for targeted discovery and projection in the program. It leaves the tool values and output limits unchanged. Keep a separate legacy control without guidance. Alternate the order across repetitions.

The default task is sales-accounting. The options `--task excel-market-research` and `--task excel-data-transformation` use the upstream instructions and workbook checks with only Excel and Filesystem. Both omit the terminal server. Report these restricted results separately from full-suite scores. The original grader may print diagnostics, so retain logs privately.

Audit local prerequisites against [the 35-task manifest](https://github.com/induction-ai/context-cup/blob/e9c8f929437659924c7f2314fc87f167a312ce71/suites/toolathlon_local.json) with a checkout named context-cup. The audit checks directories and declared servers. It does not run preprocessing or graders.

```sh
.venv/bin/python harbor/induction/sep3676/audit.py context-cup/suites/toolathlon_local.json toolathlon > readiness.csv
.venv/bin/python harbor/induction/sep3676/summarize.py --db "${XDG_DATA_HOME:-$HOME/.local/share}/opencode/opencode-local.db" "$logs"/* > traces.csv
```

The optional database check requires a unique successful OpenCode session matching the model and cache and reasoning counters. It verifies the assistant model and all assistant token totals, excluding ancillary session activity. It measures text stored for execute calls, including discovery and errors. These character counts approximate what the model sees. They exclude non-text content and provider formatting. A successful session can still fail the workbook check.

### SEP-3676 record display experiment

Run `harbor/induction/sep3676/qualify.sh rows > rows.csv` for 12 live sessions comparing typed Code Mode with and without `--rows`. Neither condition uses prompt guidance. To check the full Ledger result without inference, run `OPENCODE_SEP3676_ROWS=1 .venv/bin/python -B harbor/induction/sep3676/smoke.py`. This reconstructs all records from the display and checks them against the validated result.

The OpenCode adapter records the runtime resultSchema after SDK validation. Within one execute call, the host can display a returned array as column names and rows when it equals a validated array of records, all keys match and the representation saves space. The script keeps native values. There is no wire change, additional tool argument or server formatting request. Direct calls and legacy sessions are unchanged.

This prototype follows explicit object properties and array item types. It does not resolve references or infer types from JSON strings. It keeps at most 32 candidate arrays per execution. Equality survives the sandbox copy, so an independently constructed identical array can also match. The normal output limit still applies. The CSV field `row_displays` counts stored execute texts beginning with the display notice. Zero is a valid outcome when the script returns only computed values or a sample.

### Narrowed runtime schemas with constant fields

Run `harbor/induction/sep3676/qualify.sh constants > constants.csv` for 12 live Copilot sessions. Both arms enable row display. The treatment adds `--constants` to the pilot. Only the gateway's runtime schema selection changes. The advertised union, tool inputs, program values and prompt stay identical.

The Excel gateway knows a fixed schema for a range where every cell reports `validation: {has_validation: false}`. It checks this branch before returning it as the resultSchema for three or more cells. Mixed or missing validation data keeps the original sheet schema. The server never generates schemas from arbitrary cell contents. The narrower schema adds 61 bytes in compact JSON. The tool still sends all cells over MCP.

For a validated record array the host can display a field once under `shared` when the runtime schema declares a literal const, every record has that exact value and factoring it out saves space. The host reads the shared value from the result. The model sees a short explanation and the script still receives the original array. This prototype does not resolve schema references. The CSV counts execute responses with this display notice under `shared_displays`. A script can compute a result without ever displaying an eligible table.

To compare the same 968 cells with no inference, run the checks from the checkout parent. Each smoke test reconstructs the original records and checks equality.

```sh
.venv/bin/python -B harbor/induction/sep3676/test_constants.py
OPENCODE_SEP3676_ROWS=1 SEP3676_CONSTANTS=0 .venv/bin/python -B harbor/induction/sep3676/smoke.py
OPENCODE_SEP3676_ROWS=1 SEP3676_CONSTANTS=1 .venv/bin/python -B harbor/induction/sep3676/smoke.py
```

### Reusing results in persistent Code Mode

Run `harbor/induction/sep3676/qualify.sh reuse > reuse.csv` for 24 live sessions with Haiku and Terra. For each task and model this runs legacy and typed twice, reverses order on the second repetition and uses fresh workspaces. Each arm explicitly enables OpenCode's full Code Mode and persistent REPL. Both receive the same instruction to keep intermediate results in variables, pass values to subsequent calls and read again if the source changes. Neither arm uses the guidance, table display or constant-field experiments. The benchmark permissions stay in effect.

The only protocol difference intended for the program is the result contract. Legacy Code Mode keeps its existing structured results and automatic parsing of JSON-looking text. Typed Code Mode gets validated native values and declared return types. The prototype also uses different loopback endpoints for the two protocols, so elapsed time includes transport differences.

With `--db`, the summarizer requires a persistent REPL snapshot for every reuse run. It counts execute steps completing two or more gateway calls. Those can be parallel or dependent. The repeated call count measures exact tool and argument matches within a session. It includes legitimate verification after writes. No response caching is added. The runner never skips a tool invocation.

Compare matched grades first, then cumulative input and output tokens, steps and repeated calls. Count improvements and regressions by model and task. Two repetitions can expose instability but cannot establish a general performance gain.

For debugging, `execute_errors` counts script errors marked in OpenCode metadata even when the outer tool completed. `complexity_steps` counts stored execute outputs reporting local resource limits, including the old prototype's "Tool data too complex" message.

The typed HTTP adapter defaults to 16 MiB per decoded response. Set `OPENCODE_SEP3676_MAX_RESPONSE_BYTES` to adjust it. There is no default result node or character cap. Set `OPENCODE_SEP3676_MAX_RESULT_NODES` or `OPENCODE_SEP3676_MAX_RESULT_CHARS` for application policy. Validation defaults are 64 levels of nesting, 10,000 schema or envelope nodes and 4,000,000 schema or envelope characters. Override them with `OPENCODE_SEP3676_MAX_DEPTH`, `OPENCODE_SEP3676_MAX_SCHEMA_NODES` and `OPENCODE_SEP3676_MAX_SCHEMA_CHARS`. These settings apply to the typed adapter only. Record overrides with each run. The earlier SDK fixture at 4da3031 capped results at 32,768 nodes. Regenerate the OpenCode bundle after updating the SDK fixture.

### PDF and spreadsheet tasks

Use the existing pinned Toolathlon checkout. The PDF server needs a separate Python environment because it requires a newer MCP library than the Excel fixture. Run these commands from the checkout parent.

```sh
uv venv --python 3.12 .pdf-venv
uv pip install --python .pdf-venv/bin/python pdf-tools-mcp==0.1.4 mcp==1.30.0
harbor/induction/sep3676/qualify.sh pdf > pdf.csv
```

This runs 24 live sessions using the same paired reuse profile. To run just one condition, pass `--task course-schedule --reuse --mode code --model github-copilot/gpt-6.1-terra` to pilot.py. Add `--typed` for SEP-3676. The pilot uses Toolathlon's PDF wrapper, limits PDF access to local reads and searches, and checks FastMCP's text mirror before returning strings on the typed endpoint. The original check_local functions use two pure functions loaded from Toolathlon's helper.py without importing its agent stack.

| Task | Tool chain | Omitted server |
| --- | --- | --- |
| course-schedule | Memory, Filesystem, timetable PDF and Excel exam list to JSONL | fetch |
| reimbursement-form-filler | 40 local PDF receipts to the Excel expense template | terminal |
| university-course-selection | Search a 318-page course catalog and produce one workbook per feasible timetable | terminal |

These are restricted runs. Both protocols use identical server access and fixture copies. The reimbursement task says “last three months” but the template and receipts specify April through June 2025. Keep the prompt and original grader unchanged when comparing protocols. A model that asks for clarification without creating a workbook fails the file check. Report that separately from calculation mistakes.
