// Run in an isolated directory with the packed core, client, server and Zod.
import assert from "node:assert/strict"
import { createRequire } from "node:module"
import { z } from "zod/v4"

const require = createRequire(import.meta.url)
for (const loader of ["import", "require"]) {
  const { Client, StreamableHTTPClientTransport, ToolError } = loader === "import"
    ? await import("@modelcontextprotocol/client")
    : require("@modelcontextprotocol/client")
  const { McpServer, createMcpHandler } = loader === "import"
    ? await import("@modelcontextprotocol/server")
    : require("@modelcontextprotocol/server")
  for (const [revision, clientOptIn, serverOptIn, mode] of [
    ["draft-sep-3676", true, true],
    ["2026-07-28", true, false],
    ["2026-07-28", false, true, "auto"],
    ["2025-11-25", false, true],
    ["2025-11-25", true, true, "legacy"],
  ]) {
    const legacy = revision === "2025-11-25"
    const typed = revision === "draft-sep-3676"
    const values = ["apple", "pear"]
    let executions = 0
    let formats = 0
    const endpoint = createMcpHandler(() => {
      const server = new McpServer({ name: "catalog", version: "1" })
      server.registerValueTool("tags", {
        inputSchema: z.object({ category: z.string() }),
        outputSchema: z.array(z.string()),
        legacyContent: tags => {
          formats++
          return [{ type: "text", text: tags.join(", ") }]
        },
      }, ({ category }) => {
        executions++
        if (category !== "fruit") throw new Error("Unknown category")
        return values
      })
      server.registerTypedTool("rows", {
        inputSchema: { type: "object" }, outputSchema: {},
      }, () => ({
        result: [], resultSchema: { type: "array", maxItems: 0 }, _meta: { private: true },
      }))
      return server
    }, { experimentalTypedResults: serverOptIn })
    const client = new Client({ name: "consumer", version: "1" }, {
      experimentalTypedResults: clientOptIn,
      ...(mode ? { versionNegotiation: { mode } } : {}),
    })
    try {
      await client.connect(new StreamableHTTPClientTransport(new URL("http://localhost/mcp"), {
        fetch: (url, init) => endpoint.fetch(new Request(url, init)),
      }))
      assert.equal(client.getNegotiatedProtocolVersion(), revision)
      const { tools } = await client.listTools()
      const toolDefinition = tools.find(t => t.name === "tags")
      assert.equal(toolDefinition.outputSchema.type, legacy ? "object" : "array")
      const call = { name: "tags", arguments: { category: "fruit" } }
      if (typed) {
        assert.deepEqual(await client.callToolValue(call, { toolDefinition }), values)
        const pair = await client.callToolValueWithSchema({ name: "rows" })
        assert.deepEqual(pair, { result: [], resultSchema: { type: "array", maxItems: 0 } })
      } else {
        const reply = await client.callTool(call, { toolDefinition })
        assert.deepEqual(reply.structuredContent, legacy ? { result: values } : values)
        assert.equal(reply.content[0].text, "apple, pear")
        await assert.rejects(client.callToolTyped(call), /not negotiated/)
      }
      await assert.rejects(client.callToolValue({
        name: "tags", arguments: { category: "unknown" },
      }, { toolDefinition }), ToolError)
      assert.equal(executions, 2)
      assert.equal(formats, typed ? 0 : 1)
      console.log(loader, revision, { clientOptIn, serverOptIn, executions, formats })
    } finally {
      await client.close()
      await endpoint.close()
    }
  }
}
