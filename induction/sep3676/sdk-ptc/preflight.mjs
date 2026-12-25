import assert from "node:assert/strict"
import { Client, StreamableHTTPClientTransport, ToolError } from "@sep3676/client"

const [url, arm, name, n] = process.argv.slice(2)
const typed = arm === "typed"
const revision = typed ? "draft-sep-3676" : process.env.SEP3676_BASELINE ?? "2026-07-28"
const client = new Client({ name: "preflight", version: "1" }, {
  experimentalTypedResults: typed,
  versionNegotiation: { mode: revision === "2025-11-25" ? "legacy" : { pin: revision } },
})
try {
  await client.connect(new StreamableHTTPClientTransport(new URL(url)))
  assert.equal(client.getNegotiatedProtocolVersion(), revision)
  const { tools } = await client.listTools()
  assert.equal(tools.length, Number(n))
  const toolDefinition = tools.find(t => t.name === name)
  assert.ok(toolDefinition?.outputSchema)
  const value = await client.callToolValue({ name, arguments: {} }, { toolDefinition })
  assert.ok(value !== undefined)
  const invalid = tools.find(t => t.inputSchema.required?.length)
  assert.ok(invalid)
  await assert.rejects(client.callToolValue({ name: invalid.name, arguments: {} }, { toolDefinition: invalid }), ToolError)
  console.log(JSON.stringify(value))
} finally {
  await client.close()
}
