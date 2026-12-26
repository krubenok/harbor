// Read local SDK replies and display receipts only. Never run a generated program.
import assert from "node:assert/strict"
import { resolve } from "node:path"
import { isDeepStrictEqual } from "node:util"

const { rememberResult, typedRows } = await import(resolve("opencode/packages/core/src/codemode/typed-rows.ts"))
process.env.OPENCODE_SEP3676_ROWS = "1"
const [header, ...body] = (await Bun.file(Bun.argv[2]).text()).trimEnd().split("\n")
const schemas = new Map(JSON.parse(header).catalog.map((t) => [t.name, t.outputSchema]))
const results = body.map((s) => JSON.parse(s))
let arrays = 0
let records = 0
let compact = 0
let ordinary = 0
for (const { text, calls } of await Bun.stdin.json()) {
  // The two-line display precedes any warnings and logs. Neither encoding changes those.
  const [legend, json] = text.split("\n")
  const shown = [legend, json].join("\n")
  const before = arrays
  const expanded = JSON.parse(json, (_, item) => {
    if (!Array.isArray(item?.columns) || !Array.isArray(item?.rows)) return item
    const { columns, rows } = item
    assert.equal(new Set(columns).size, columns.length)
    arrays++
    records += rows.length
    return rows.map((row) => {
      assert.equal(row.length, columns.length)
      return Object.fromEntries(columns.map((key, i) => [key, row[i]]))
    })
  })
  assert.ok(arrays > before)
  const renderer = typedRows()
  for (const [name, args, value] of results) {
    if (!calls.some((call) => call.tool === "gw." + name && isDeepStrictEqual(call.input ?? {}, args))) continue
    rememberResult(value, schemas.get(name))
    renderer.collect(value)
  }
  // The real renderer only accepts complete arrays equal to a registered SDK value.
  assert.ok(renderer.render(expanded) === shown, "Display disagrees with the SDK call")
  ordinary += Buffer.byteLength(JSON.stringify(expanded))
  compact += Buffer.byteLength(shown)
}
console.log(JSON.stringify({ arrays, records, ordinary, compact }))
