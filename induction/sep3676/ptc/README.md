# Reproducing the SEP-3676 Code Mode comparison

[Results and limitations](report.md) · [80 session records](all.csv) · [Five task IDs](selection.csv) · [Route tie check](ties.txt) · [SEP-3676](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/3676)

Both arms ran OpenCode's full persistent Code Mode through GitHub Copilot. The legacy gateway provided content and structuredContent with outputSchema, wrapping arrays in an object. The experimental gateway returned a native result and resultSchema. Both used the same simulated APIs, equivalent field schemas, OpenCode task prompts and upstream PTC-Bench graders. The comparison includes changes to how OpenCode exposes the typed results and return declarations.

The original five tasks were drawn from the 23 main PTC-Bench tasks that involve multiple APIs. In dataset order, use Python's random.Random(3676) and choose one ID per prefix in the order ptc_multi_, ptc_yelp_, ptc_code_, ptc_chain_, ptc_combined_. We kept these same tasks when adding the four new models. Each model ran once per task and arm. The earlier four models ran in separate batches. All actions, including payments, used simulated state.

## Recalculate the tables offline

Run these commands in this directory with Python 3.12. No model access or third-party modules are needed.

```sh
python3 summary.py
```

The CSV contains metrics and failed check names only. The input column includes cache reads and writes. excl_reads excludes cache reads and includes writes. errors counts MCP error responses. execute_errors counts Code Mode cells with script errors. The summary compares totals on matched task/model pairs, then restricts to pairs that passed both ways. A sensitivity check removes two tasks with inconsistent fare calculations. All grades remain as recorded. See the report before interpreting these exploratory results.

## Prepare a live replay

Use a fresh private directory with Node 24, pnpm 10.26.1, Bun 1.4.4, Python 3.12 and uv. Copy this folder as candidates/expanded. The commands below start from the fresh directory and clone the reproduction branch for that copy. The pinned TypeScript SDK revision is the one OpenCode actually used. The subsequent SDK and conformance fixture for multiline strings is independent of these measurements.

```sh
umask 077
git clone --branch sep/3676-toolathlon https://github.com/krubenok/harbor harbor
mkdir candidates
cp -R harbor/induction/sep3676/ptc candidates/expanded
git clone https://github.com/krubenok/opencode opencode
git -C opencode checkout 818a73471664b3724f550ca3d6cee4e5941e6262
git clone https://github.com/krubenok/typescript-sdk sdk
git -C sdk checkout 075254727501c52b6c31f8e5164483582fccb1ab
(cd sdk && pnpm install --frozen-lockfile)
(cd opencode && bun install --frozen-lockfile --ignore-scripts --filter opencode --filter @opencode/cli)
opencode/script/sep3676/prepare.sh "$PWD/sdk"
cd candidates
git clone https://github.com/HuanzhiMao/I-PTC
git -C I-PTC checkout fa4462e5ad1ea3cde2011aaf6396de5d76da4489
uv venv --python 3.12
uv pip install -r expanded/requirements.txt
mkdir -p expanded/runs
.venv/bin/python -B expanded/ties.py
```

The tie check can run before inference. It uses local fixture data to enumerate eligible routes. After inference it also checks the cost of the venue pairs in the replay logs.

## Run OpenCode

These commands use Copilot quota. The all option runs up to 80 sessions with four concurrent workers. Use new for only Grok 4.7, MAI Code 2 Flash, Sonnet 5.6 and GPT-6.1 Sol, or previous for Luna, MAI Code 2, Haiku and Terra. Each subset runs 40 sessions. The two subsets can share the same runs directory. Keep the profile, logs and database private. Use an isolated machine with no unrelated credentials or data.

```sh
export HOME="$(cd .. && pwd)/home"
mkdir -p "$HOME"
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME
export OPENCODE_DISABLE_MODELS_FETCH=1
../opencode/script/sep3676/copilot.sh login
.venv/bin/python -B expanded/batch.py all >expanded/progress 2>&1
.venv/bin/python -B expanded/audit.py
.venv/bin/python -B expanded/report.py
.venv/bin/python -B expanded/ties.py
.venv/bin/python -B expanded/summary.py replay.csv
```

The launcher pins the eight model IDs in trial.py. Availability and model behavior can change. Check progress for FAILED lines. Restarting skips completed session files. Keep one directory per replicate. The final comparison requires all 80 sessions. The report checks session ID, model, persistent snapshot and assistant token records. The protocol gateway rejects catalog and invocation requests on the opposite endpoint. Exact token totals and scores will vary with sampling, cache reuse and the clock. The original OpenCode prompt did not include the upstream Python harness's simulated-time instruction. That can affect relative dates.
