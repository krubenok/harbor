// Run via bun - from the OpenCode core package. Only the first line of each
// trace (the tool catalog) is used. No model-generated program is executed.
import assert from "node:assert/strict"
import { basename } from "node:path"
import { CodeMode, Tool } from "@opencode/codemode"
import { Effect } from "effect"

const bytes = (value) => Buffer.byteLength(JSON.stringify(value))
async function discover(catalog, runtimeSchema) {
  const gw = Object.fromEntries(
    catalog.map((t) => [
      t.name,
      Tool.make({
        description: t.description,
        input: t.inputSchema,
        output: t.outputSchema,
        runtimeSchema,
        execute: () => {
          throw new Error("Discovery only")
        },
      }),
    ]),
  )
  const runtime = CodeMode.make({ tools: { gw } })
  const found = await Effect.runPromise(runtime.execute(`return search({namespace:"gw",limit:${catalog.length}})`))
  assert.equal(found.ok, true)
  assert.equal(found.value.items.length, catalog.length)
  assert.equal(found.value.remaining, 0)
  return found.value
}

console.log("task,tools,released_full,draft_full,released_signatures,draft_signatures")
const seen = new Set()
for (const path of Bun.argv.slice(2)) {
  const task = basename(path).match(/^(ptc_\w+)-6-typed\.private$/)?.[1]
  assert.ok(task && !seen.has(task))
  seen.add(task)
  const { catalog } = JSON.parse((await Bun.file(path).text()).split("\n", 1)[0])
  const release = await discover(catalog, false)
  const draft = await discover(catalog, true)
  assert.deepEqual(
    release.items.map((t) => [t.path, t.description]),
    draft.items.map((t) => [t.path, t.description]),
  )
  const signatures = (response) => response.items.map((t) => t.signature)
  console.log(
    [task, catalog.length, bytes(release), bytes(draft), bytes(signatures(release)), bytes(signatures(draft))].join(
      ",",
    ),
  )
}
assert.ok(seen.size)
