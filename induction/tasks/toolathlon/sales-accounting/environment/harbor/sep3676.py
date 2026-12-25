"""Opt-in, isolated SEP-3676 profile for sales-accounting. SSE stays unchanged."""

import json

from jsonschema import Draft202012Validator

REV = "draft-sep-3676"
KEY = "io.modelcontextprotocol/protocolVersion"
TEXT = {"type": "string"}


def array(item):
    return {"type": "array", "items": item}


def record(**props):
    return {"type": "object", "properties": props, "required": list(props)}


ENTITY = record(name=TEXT, entityType=TEXT, observations=array(TEXT))
EDGE = record(**{"from": TEXT, "to": TEXT, "relationType": TEXT})
GRAPH = record(entities=array(ENTITY), relations=array(EDGE))
# The pinned memory server explicitly JSON.stringify's these six return types.
MEMORY = {
    "read_graph": GRAPH,
    "search_nodes": GRAPH,
    "open_nodes": GRAPH,
    "create_entities": array(ENTITY),
    "create_relations": array(EDGE),
    "add_observations": array(record(entityName=TEXT, addedObservations=array(TEXT))),
}


CELL = record(
    address=TEXT, row={"type": "integer"}, column={"type": "integer"}, value={}
)
SHEET = record(range=TEXT, sheet_name=TEXT, cells=array(CELL))
# This is a fixed server-defined branch. Never copy arbitrary tool data into schemas.
PLAIN_CELL = record(
    **CELL["properties"], validation={"const": {"has_validation": False}}
)
PLAIN_SHEET = record(range=TEXT, sheet_name=TEXT, cells=array(PLAIN_CELL))
EMPTY = {"const": "No data found in specified range"}
EXCEL = {"oneOf": [SHEET, EMPTY]}


def input_schema(tool):
    """Project only the pinned filesystem server's compatible draft-07 subset."""
    source = tool.input_schema
    if (
        tool.server_name != "filesystem"
        or source.get("$schema") != "http://json-schema.org/draft-07/schema#"
    ):
        return source

    def check(node):
        # In particular, draft-07 tuple items and dependencies need real
        # translation. Refuse unfamiliar vocabulary instead of relabeling it.
        if not isinstance(node, dict) or node.keys() - {
            "type",
            "description",
            "required",
            "default",
            "enum",
            "properties",
            "items",
            "additionalProperties",
        }:
            raise ValueError("Unsupported filesystem input schema")
        for child in node.get("properties", {}).values():
            check(child)
        if "items" in node:
            check(node["items"])
        if not isinstance(node.get("additionalProperties", True), bool):
            check(node["additionalProperties"])

    translated = {key: value for key, value in source.items() if key != "$schema"}
    check(translated)
    translated["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(translated)
    return translated


def schema(tool):
    if tool.server_name == "excel" and tool.backend_name == "read_data_from_excel":
        return EXCEL
    if tool.server_name == "memory":
        return MEMORY.get(tool.backend_name, TEXT)
    return TEXT


def failure(message):
    return {
        "resultType": "complete",
        "isError": True,
        "result": message,
        "resultSchema": TEXT,
    }


def complete(tool, raw, *, constants=False):
    if raw.get("isError"):
        return failure("Tool execution failed")
    shape = schema(tool)
    blocks = raw.get("content", [])
    if (
        "structuredContent" in raw
        and tool.server_name in {"excel", "pdf-tools"}
        and set(raw["structuredContent"]) == {"result"}
    ):
        # FastMCP wraps annotated str returns in an object. Require an identical text mirror.
        if len(blocks) != 1 or raw["structuredContent"]["result"] != blocks[0].get(
            "text"
        ):
            raise ValueError("Conflicting FastMCP mirrors")
        raw = {"content": blocks}
    if shape != TEXT and "structuredContent" in raw:
        value = raw["structuredContent"]
    else:
        if len(blocks) != 1 or blocks[0]["type"] != "text":
            raise ValueError("Unsupported result shape")
        text = blocks[0]["text"]
        if shape == TEXT and "structuredContent" in raw:
            raise ValueError("Unmapped structured result")
        if tool.server_name in {"excel", "pdf-tools"} and text.startswith("Error:"):
            return failure(f"{tool.server_name} operation failed")
        value = (
            text
            if shape == TEXT or (shape == EXCEL and text == EMPTY["const"])
            else json.loads(text)
        )
    Draft202012Validator(shape).validate(value)
    runtime = (EMPTY if isinstance(value, str) else SHEET) if shape == EXCEL else shape
    if (
        constants
        and runtime is SHEET
        and len(value["cells"]) >= 3
        and Draft202012Validator(PLAIN_SHEET).is_valid(value)
    ):
        runtime = PLAIN_SHEET
    return {"resultType": "complete", "result": value, "resultSchema": runtime}


async def dispatch(gateway, request, version):
    rpc = {"jsonrpc": "2.0", "id": request.get("id")}

    def error(code, message):
        return {**rpc, "error": {"code": code, "message": message}}

    params = request.get("params", {})
    if version != REV or params.get("_meta", {}).get(KEY) != REV:
        return error(-32602, "Expected isolated SEP-3676 revision")
    method = request.get("method")
    if method == "server/discover":
        result = {
            "resultType": "complete",
            "supportedVersions": [REV],
            "capabilities": {"tools": {}},
        }
    elif method == "tools/list":
        tools = []
        for t in gateway.registry.list_tools():
            tool = gateway.registry.get(t["name"])
            tools.append(
                dict(t, inputSchema=input_schema(tool), outputSchema=schema(tool))
            )
        result = {
            "resultType": "complete",
            "cacheScope": "private",
            "ttlMs": 0,
            "tools": tools,
        }
    elif method == "tools/call":
        tool = gateway.registry.get(params.get("name"))
        if not tool:
            return error(-32602, "Unknown tool")
        args = params.get("arguments", {})
        if not Draft202012Validator(input_schema(tool)).is_valid(args):
            result = failure("Tool arguments rejected")
        else:
            response = await gateway.core.handle_json_rpc(request)
            if "error" in response:
                return error(response["error"]["code"], "Tool protocol failure")
            try:
                result = complete(
                    tool,
                    response["result"],
                    constants=getattr(gateway, "constants", False),
                )
            except Exception:  # noqa: BLE001 - never forward raw backend exceptions
                return error(-32603, "Invalid backend result")
    else:
        return error(-32601, "Unknown method")
    return dict(rpc, result=result)


def install(app, gateway):
    from aiohttp import web

    async def handle(request):
        if request.headers.get("Origin"):
            raise web.HTTPForbidden()
        data = await request.json()
        return web.json_response(
            await dispatch(gateway, data, request.headers.get("MCP-Protocol-Version"))
        )

    app.router.add_post("/sep-3676", handle)
