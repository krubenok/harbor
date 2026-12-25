"""No inference. Connect the OpenCode adapter to three real stdio servers via a loopback gateway."""

import asyncio
import os
import shutil
import sys
import tarfile
import tempfile
from contextlib import AsyncExitStack
from pathlib import Path
from types import SimpleNamespace

from aiohttp import web
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openpyxl import load_workbook

folder = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(folder / "tasks/toolathlon/sales-accounting/environment/harbor"))
import sep3676 as sep  # noqa: E402 - load the gateway from the task image source.

PDF_TASKS = (
    "course-schedule",
    "reimbursement-form-filler",
    "university-course-selection",
)


async def main(root, pilot=None, options=None):
    listing, records, sessions = [], {}, {}
    task = (
        root
        / "toolathlon/tasks/finalpool"
        / (options.task if options else "sales-accounting")
    )
    async with AsyncExitStack() as stack:
        work = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        shutil.copytree(task / "initial_workspace", work, dirs_exist_ok=True)
        if task.name == "reimbursement-form-filler":
            archive = work / "bills/bills.tar.gz"
            with tarfile.open(archive) as bundle:
                bundle.extractall(
                    archive.parent,
                    members=[
                        m for m in bundle if m.isfile() and m.name.endswith(".pdf")
                    ],
                    filter="data",
                )
            archive.unlink()
        book = work / "Account_Book.xlsx"

        for name, command, args in [
            ("memory", root / "fixtures/node_modules/.bin/mcp-server-memory", []),
            (
                "filesystem",
                root / "fixtures/node_modules/.bin/mcp-server-filesystem",
                [str(work)],
            ),
            ("excel", Path(sys.executable).parent / "excel-mcp-server", ["stdio"]),
            (
                "pdf-tools",
                root / ".pdf-venv/bin/python",
                [
                    str(
                        root
                        / "toolathlon/utils/local_servers/pdf_tools_local_wrapper.py"
                    ),
                    "--workspace_path",
                    str(work),
                    "--tempfile_dir",
                    str(work / ".pdf_tools_tempfiles"),
                ],
            ),
        ]:
            if name == "pdf-tools" and task.name not in PDF_TASKS:
                continue
            if name == "memory" and task.name not in (
                "sales-accounting",
                "course-schedule",
            ):
                continue
            params = StdioServerParameters(
                command=str(command),
                args=args,
                cwd=str(work),
                env={
                    "PATH": os.environ["PATH"],
                    "MEMORY_FILE_PATH": str(work / "memory/memory.json"),
                },
            )
            streams = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(*streams))
            await session.initialize()
            sessions[name] = session
            for t in (await session.list_tools()).tools:
                if name == "pdf-tools" and t.name in (
                    "merge_pdfs",
                    "extract_pdf_pages",
                ):
                    continue
                t.inputSchema.setdefault(
                    "type", "object"
                )  # Match Toolathlon _tool_to_dict.
                key = name + "-" + t.name
                if (
                    key == "filesystem-list_directory"
                    and "path" not in t.inputSchema.get("properties", {})
                ):
                    raise RuntimeError(
                        "Filesystem path schema missing. Install the pinned fixture dependencies."
                    )
                records[key] = SimpleNamespace(
                    server_name=name, backend_name=t.name, input_schema=t.inputSchema
                )
                listing.append(
                    {
                        "name": key,
                        "inputSchema": t.inputSchema,
                        "description": t.description or "",
                    }
                )

        async def call(req):
            p = req["params"]
            t = records[p["name"]]
            if t.server_name == "pdf-tools" and "pdf_file_path" in p["arguments"]:
                path = p["arguments"]["pdf_file_path"]
                if (
                    not isinstance(path, str)
                    or "://" in path
                    or not (work / path).resolve().is_relative_to(work)
                ):
                    return {
                        "result": {
                            "isError": True,
                            "content": [
                                {
                                    "type": "text",
                                    "text": "Only local workspace PDFs allowed",
                                }
                            ],
                        }
                    }
            result = await sessions[t.server_name].call_tool(
                t.backend_name, p["arguments"]
            )
            return {"result": result.model_dump(mode="json", exclude_none=True)}

        app = web.Application()
        gateway = SimpleNamespace(
            constants=options.constants
            if options
            else os.environ.get("SEP3676_CONSTANTS") == "1",
            registry=SimpleNamespace(get=records.get, list_tools=lambda: listing),
            core=SimpleNamespace(handle_json_rpc=call),
        )
        sep.install(app, gateway)
        if pilot:
            return await pilot(app, gateway, work, task, root, options)
        runner = web.AppRunner(app)
        await runner.setup()
        stack.push_async_callback(runner.cleanup)
        await web.TCPSite(runner, "127.0.0.1", 8765).start()
        sheet = load_workbook(book, read_only=True).active.title
        child = await asyncio.create_subprocess_exec(
            "bun", str(root / "opencode/script/sep3676/smoke.mjs"), str(book), sheet
        )
        assert await child.wait() == 0


if __name__ == "__main__":
    asyncio.run(main(Path.cwd()))
