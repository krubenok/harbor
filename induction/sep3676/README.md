# SEP-3676 · OpenCode and Toolathlon

The first check exercises the existing sales-accounting fixture and three real MCP servers. It runs the OpenCode adapter directly under Node, without a model or the Harbor job runner. It cannot establish model performance.

## Reproduce the check

Use Node 24, Python 3.12, uv, pnpm 10.26.1 and an unused loopback port 8765. Start in a directory containing the modified harbor and opencode branches, named exactly as below. Their bases are induction-ai/harbor at 9a3cbee160e9340ce0f244626c0aa74ca6e76232 and anomalyco/opencode at 1df3dca34ca83a4894fb6c1bf90c84ebbb2cf3ac. For a patch distribution, clone each base and apply its matching patch with git am.

```sh
git clone https://github.com/induction-ai/Toolathlon.git toolathlon
git -C toolathlon checkout 0bddb3d93ff48c2d5c436e480f5a8441267ef004
git clone https://github.com/krubenok/typescript-sdk.git sdk
git -C sdk checkout 658b40e3fafa44ccc6995d9b9053bdb3c6bd480b
(cd sdk && pnpm install --frozen-lockfile)
opencode/script/sep3676/prepare.sh "$PWD/sdk"
uv venv --python 3.12 .venv
uv pip install -r harbor/induction/sep3676/requirements.txt
mkdir -p fixtures
cp harbor/induction/sep3676/fixtures/package*.json fixtures/
npm ci --prefix fixtures
.venv/bin/python -B harbor/induction/sep3676/smoke.py
```

The smoke test creates a disposable copy of the workbook and memory graph. It expects 41 remote tools, 15 graph entities and four cells. It checks chained memory calls, lists files, writes a value from Memory into the copied workbook and reads it back. It checks argument errors, unknown tools and rejection of a nonexperimental version. No inference credentials are needed. The smoke registry omits Harbor auxiliary tools.

## Integration boundary

The upstream tools still speak legacy MCP. The gateway is the SEP server seen by OpenCode. It explicitly maps six Memory operations and one Excel range read from documented serialized results. Empty Excel ranges use the string branch. Other tools default to strings and unsupported structured values fail closed. This is a single-page text and record profile. Audit the remaining operations before scoring, including backend errors encoded as ordinary text.

For the Harbor integration, rebuild the sales-accounting environment including the gateway changes. Set SEP3676=1 in the gateway environment. Prepare the SDK bundle before building the OpenCode branch. Ensure Harbor uses that build instead of installing the latest CLI. Set the Harbor agent option sep3676=true (OPENCODE_SEP3676=1 in the agent process) for typed discovery and invocation. Leave it unset for the control. Only gw at http://127.0.0.1:8765/sse is eligible. SSE still establishes the connection. Typed tools use a separate loopback HTTP endpoint and draft-sep-3676 revision. Report this transport difference when measuring latency. No released MCP revision is repurposed.

## GitHub Copilot

Keep OpenCode credentials in a private profile outside task files and exported logs. The patched Harbor adapter uses /run/sep3676 for Copilot only. Provision this as a private, writable, non-exported profile for the runner before any live evaluation. Never commit the credential store. With the prepared OpenCode executable on PATH, run the following in that profile.

```sh
export XDG_DATA_HOME=/run/sep3676/data XDG_STATE_HOME=/run/sep3676/state
opencode/script/sep3676/copilot.sh login
opencode/script/sep3676/copilot.sh check
```

Confirm the exact model IDs against the signed-in catalog. SONNET_MODEL and SOL_MODEL allow provider-qualified aliases. Use only Copilot, with the reviewed copilot.json configuration in the run process. The catalog check does not prove inference access. Verify the actual provider, model, effort and agent build in a pilot before scheduling more jobs.

## Remaining qualification

Verify a stock OpenCode Harbor run and the modified build against the original grader. Prevent shell, workspace and network shortcuts around the designated tools. Check direct and Code Mode exposures independently. Compare matched legacy and typed runs on the same task and model. Do not publish raw conversations or credentials.
