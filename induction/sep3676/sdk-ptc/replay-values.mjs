// Re-encode a fixed trace. No inference, simulator mutations or network.
import assert from "node:assert/strict"
import { readFileSync, writeFileSync } from "node:fs"
import { Client, StreamableHTTPClientTransport } from "@sep3676/client"
import { createMcpHandler, McpServer } from "@sep3676/server"

async function replay(catalog, calls, revision, shortText = false) {
  const typed = revision === "draft-sep-3676"
  const sizes = []
  let current
  const endpoint = createMcpHandler(() => {
    const server = new McpServer({ name: "replay", version: "1" }, { capabilities: { tools: { listChanged: false } } })
    for (const { name, ...definition } of catalog) {
      // Use a minimal acknowledgement to avoid duplicating the full payload.
      // Measure this separately, with identical arguments and values.
      if (shortText) definition.legacyContent = () => [{ type: "text", text: "OK" }]
      server.registerTypedTool(name, definition, (args) => {
        assert.equal(name, current[0])
        assert.deepEqual(args, current[1])
        return { result: current[2] }
      })
    }
    return server
  }, { experimentalTypedResults: true })
  const client = new Client({ name: "replay", version: "1" }, {
    experimentalTypedResults: typed,
    versionNegotiation: { mode: { pin: revision } },
  })
  try {
    await client.connect(new StreamableHTTPClientTransport(new URL("http://localhost/mcp"), {
      fetch: async (url, init) => {
        const request = new Request(url, init)
        const response = await endpoint.fetch(request)
        if (request.headers.get("mcp-method") === "tools/call") {
          assert.equal(response.status, 200)
          const bytes = await response.clone().arrayBuffer()
          const body = new TextDecoder().decode(bytes)
          const rpc = response.headers.get("content-type")?.startsWith("text/event-stream")
            ? body.split(/\r?\n/).filter(line => line.startsWith("data:")).map(line => JSON.parse(line.slice(5))).find(item => item.result)
            : JSON.parse(body)
          const reply = rpc.result
          if (typed) {
            assert.ok(!("content" in reply || "structuredContent" in reply))
            assert.deepEqual(reply.result, current[2])
            assert.ok(reply.resultSchema)
          } else {
            assert.deepEqual(reply.structuredContent, current[2])
            assert.equal(reply.content.length, 1)
            assert.equal(reply.content[0].type, "text")
            const value = current[2]
            const text = typeof value === "string" ? value : JSON.stringify(value)
            assert.equal(reply.content[0].text, shortText ? "OK" : text)
          }
          sizes.push(bytes.byteLength)
        }
        return response
      },
    }))
    assert.equal(client.getNegotiatedProtocolVersion(), revision)
    const { tools } = await client.listTools()
    const listed = new Map(tools.map(t => [t.name, t]))
    for (const [name, args, result] of calls) {
      current = [name, args, result]
      const toolDefinition = listed.get(name)
      assert.ok(toolDefinition)
      const received = await client.callToolValue({ name, arguments: args }, { toolDefinition })
      assert.deepEqual(received, result)
    }
    assert.equal(sizes.length, calls.length)
    return sizes
  } finally {
    await client.close()
    await endpoint.close()
  }
}

for (const path of process.argv.slice(2)) {
  assert.ok(path.endsWith(".private"))
  const [header, ...records] = readFileSync(path, "utf8").trimEnd().split("\n")
  const calls = records.map(row => JSON.parse(row))
  const { catalog } = JSON.parse(header)
  const legacy = await replay(catalog, calls, "2026-07-28")
  const typed = await replay(catalog, calls, "draft-sep-3676")
  const single = await replay(catalog, calls, "2026-07-28", true)
  const sizes = calls.map(([, , value], i) => [
    Array.isArray(value) ? "array" : value === null ? "null" : typeof value,
    Buffer.byteLength(JSON.stringify(value)), legacy[i], typed[i], single[i],
  ])
  writeFileSync(path.slice(0, -8) + ".sizes", JSON.stringify(sizes), { mode: 0o600 })
  console.log(path, calls.length, "identical")
}
