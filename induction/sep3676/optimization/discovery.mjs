// Run via bun - from the OpenCode core package. Use only the tool catalog
// from each trace. The search program below is fixed and never calls a server.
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
  const run = async (code) => {
    const found = await Effect.runPromise(runtime.execute(code))
    assert.equal(found.ok, true)
    return found.value
  }
  const full = await run(`return search({namespace:"gw",limit:${catalog.length}})`)
  assert.equal(full.items.length, catalog.length)
  assert.equal(full.remaining, 0)
  const pages = await run(`
    const pages = []
    let next = {offset: 0}
    while (next && pages.length < ${catalog.length}) {
      const r = await search({namespace:"gw", offset:next.offset})
      pages.push({signatures: r.items.map(t => t.signature), next: r.next})
      next = r.next
    }
    return pages`)
  const signatures = full.items.map((t) => t.signature)
  assert.deepEqual(
    pages.flatMap((page) => page.signatures),
    signatures,
  )
  assert.equal(pages.at(-1).next, null)
  let count = 0
  for (const page of pages) {
    count += page.signatures.length
    assert.deepEqual(page.next, count === catalog.length ? null : { offset: count })
  }
  return {
    tools: full.items.map((t) => [t.path, t.description]),
    byPath: Object.fromEntries(full.items.map((t) => [t.path, t.signature])),
    full: bytes(full),
    signatures: bytes(signatures),
    pages: pages.length,
    paged: pages.reduce((sum, p) => sum + bytes(p), 0),
  }
}

const compare = Bun.argv[2] === "--signatures"
if (!compare) console.log("task,tools,released_full,draft_full,released_signatures,draft_signatures,pages,released_paged,draft_paged")
const seen = new Set()
for (const path of Bun.argv.slice(compare ? 3 : 2)) {
  const task = basename(path).match(/^(ptc_\w+)-6-typed\.private$/)?.[1]
  assert.ok(task && !seen.has(task))
  seen.add(task)
  const { catalog } = JSON.parse((await Bun.file(path).text()).split("\n", 1)[0])
  const a = await discover(catalog, false)
  const b = await discover(catalog, true)
  assert.deepEqual(a.tools, b.tools)
  assert.equal(a.pages, b.pages)
  if (compare) {
    console.log(JSON.stringify({ task, legacy: a.byPath, typed: b.byPath }))
    continue
  }
  console.log([task, catalog.length, a.full, b.full, a.signatures, b.signatures, a.pages, a.paged, b.paged].join(","))
}
assert.ok(seen.size)
