// The same SDK, registration, simulator and endpoint serve both arms.
// The Python process owns only the upstream benchmark state and verifier.
import assert from "node:assert/strict"
import { createServer } from "node:http"
import { createInterface } from "node:readline"
import { createMcpHandler, McpServer } from "@sep3676/server"

const lines = createInterface({ input: process.stdin, crlfDelay: Infinity })[Symbol.asyncIterator]()
const { tools, arm, baseline } = JSON.parse((await lines.next()).value)
const typed = arm === "typed"
const version = typed ? "draft-sep-3676" : baseline
const legacy = version === "2025-11-25"
const send = (event) => process.stdout.write(JSON.stringify(event) + "\n")
const pending = new Map()
let sequence = 0
function invoke(name, args) {
  const id = ++sequence
  const { promise, resolve, reject } = Promise.withResolvers()
  pending.set(id, { resolve, reject })
  send({ kind: "invoke", id, name, args })
  return promise
}

const handler = createMcpHandler(() => {
  const server = new McpServer({ name: "benchmark", version: "1" }, { capabilities: { tools: { listChanged: false } } })
  for (const { name, ...definition } of tools) {
    server.registerTypedTool(name, definition, async (args) => ({ result: await invoke(name, args) }))
  }
  return server
}, { experimentalTypedResults: true })

// Observe the already encoded SDK messages. No MCP replies are synthesized here.
function observe(request, response, body) {
  const { method, params } = request
  if (!("id" in request)) return
  const messages = response.headers.get("content-type")?.startsWith("text/event-stream")
    ? body.split(/\r?\n/).filter(line => line.startsWith("data:")).map(line => JSON.parse(line.slice(5)))
    : [JSON.parse(body)]
  const rpc = messages.find(m => m.id === request.id)
  assert.ok(rpc?.result, method + " returned protocol error " + rpc?.error?.code)
  const value = rpc.result
  const record = { kind: "wire", method, version, bytes: Buffer.byteLength(body) }
  if (method === "initialize") assert.equal(value.protocolVersion, version)
  if (method === "server/discover") assert.ok(value.supportedVersions.includes(version))
  if (method === "tools/list") {
    assert.equal(value.tools.length, tools.length)
    const definitions = new Map(tools.map(t => [t.name, t]))
    for (const item of value.tools) {
      const expected = definitions.get(item.name)
      assert.ok(expected)
      assert.deepEqual(item.inputSchema, expected.inputSchema)
      const wrapped = legacy && expected.outputSchema.type !== "object"
      assert.deepEqual(wrapped ? item.outputSchema.properties.result : item.outputSchema, expected.outputSchema)
    }
    record.tools = value.tools.length
  }
  if (method === "tools/call") {
    record.name = params.name
    record.error = value.isError === true
    if (typed) {
      assert.equal(value.resultType, "complete")
      assert.ok("result" in value && value.resultSchema && !("content" in value || "structuredContent" in value))
      if (record.error) {
        assert.equal(typeof value.result, "string")
        assert.deepEqual(value.resultSchema, { type: "string" })
      } else assert.deepEqual(value.resultSchema, tools.find(t => t.name === params.name).outputSchema)
    } else {
      assert.ok(Array.isArray(value.content) && !("result" in value || "resultSchema" in value))
      if (!record.error) assert.ok("structuredContent" in value)
    }
  }
  send(record)
}

const server = createServer(async (req, res) => {
  try {
    if (req.headers.origin || req.headers.host !== "127.0.0.1:" + server.address().port ||
        req.url.split("?")[0] !== "/sse") return void res.writeHead(403).end()
    if (req.method !== "POST") return void res.writeHead(405).end()
    const parts = []
    for await (const part of req) parts.push(part)
    const data = Buffer.concat(parts)
    const message = JSON.parse(data)
    const requested = req.headers["mcp-protocol-version"]
    if (message.method !== "initialize") assert.equal(requested, version)
    if (!legacy) assert.equal(message.params._meta["io.modelcontextprotocol/protocolVersion"], version)
    else assert.equal(message.params?._meta?.["io.modelcontextprotocol/protocolVersion"], undefined)
    const headers = new Headers()
    for (const [key, values] of Object.entries(req.headersDistinct)) for (const value of values) headers.append(key, value)
    const response = await handler.fetch(new Request("http://" + req.headers.host + req.url, { method: "POST", headers, body: data }))
    const body = await response.text()
    observe(message, response, body)
    res.writeHead(response.status, Object.fromEntries(response.headers)).end(body)
  } catch (error) {
    send({ kind: "fault", error: error.message.slice(0, 500) })
    res.writeHead(500).end()
  }
})
// A model may think for longer than Node's default idle socket timeout.
// Keep this trial's connections available until the 15-minute trial deadline.
server.keepAliveTimeout = 905_000
server.listen(0, "127.0.0.1", () => send({ kind: "ready", port: server.address().port }))
for await (const line of lines) {
  const { id, result, error } = JSON.parse(line)
  const call = pending.get(id)
  pending.delete(id)
  if (error !== undefined) call.reject(new Error(error))
  else call.resolve(result)
}
server.close()
server.closeAllConnections()
for (const call of pending.values()) call.reject(new Error("Stopped"))
await handler.close()
