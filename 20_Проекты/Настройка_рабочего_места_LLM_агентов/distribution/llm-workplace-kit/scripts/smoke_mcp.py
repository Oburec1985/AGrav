"""Exercise the installed stdio server with real embeddings in disposable storage.

Run with the installed venv Python; no harness configuration or personal facts
are touched. Two separate processes prove persistence and release of the DB lock.
"""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
import uuid

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def content(result):
    assert not result.isError, result
    return "\n".join(block.text for block in result.content if block.type == "text")


async def check_session(server, marker, first_run):
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            names = {tool.name for tool in (await session.list_tools()).tools}
            assert len(names) == 8, names
            if first_run:
                result = await session.call_tool("save_memory_fact", {
                    "fact": marker, "tags": ["deployment-smoke"],
                    "project_context": "deployment-smoke"})
                assert "ID:" in content(result), result
                result = await session.call_tool("sync_vault_notes", {"dry_run": False})
                assert "успешно" in content(result), result
                result = await session.call_tool("search_vault_notes", {"query": marker})
                assert marker in content(result), result
                assert "check.md" in content(result), result
            result = await session.call_tool("search_memory_facts", {
                "query": marker, "tags": ["deployment-smoke"]})
            assert marker in content(result), result
            result = await session.call_tool("list_memory_facts", {"limit": 5})
            assert marker in content(result), result
            if not first_run:
                facts = json.loads(content(result))
                if isinstance(facts, dict):
                    facts = facts.get("result", [facts])
                own_fact = next(fact for fact in facts if fact["fact"] == marker)
                result = await session.call_tool("delete_memory_fact", {"fact_id": own_fact["id"]})
                assert "успешно" in content(result), result
                result = await session.call_tool("list_memory_facts", {"limit": 5})
                assert marker not in content(result), result
            return sorted(names)


async def run(install_root):
    config = tomllib.loads((install_root / "local_memory_db.generated.toml").read_text("utf-8"))
    entry = config["mcp_servers"]["local_memory_db"]
    marker = f"Проверка переноса рабочего места {uuid.uuid4()}"
    with tempfile.TemporaryDirectory(prefix="memorydb-smoke-") as scratch:
        vault = Path(scratch) / "vault"
        notes = vault / "20_Проекты" / "Smoke"
        notes.mkdir(parents=True)
        (notes / "check.md").write_text(f"# Проверка запуска\n\n{marker}\n", "utf-8")
        environment = dict(os.environ, **entry["env"])
        environment.update(MEMORY_DATA_DIR=str(Path(scratch) / "data"),
                           AGRAV_ROOT=str(vault), PYTHONIOENCODING="utf-8")
        server = StdioServerParameters(command=entry["command"], args=entry["args"], env=environment)
        names = await check_session(server, marker, True)
        await check_session(server, marker, False)
        print(json.dumps({"status": "PASS", "transport": "stdio", "tools": names,
                          "checked": ["initialize", "list_tools", "save", "semantic_search",
                                      "list", "vault_sync", "vault_search", "restart_persistence", "delete"]}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("install_root", type=Path)
    options = parser.parse_args()
    asyncio.run(asyncio.wait_for(run(options.install_root.resolve()), timeout=600))
