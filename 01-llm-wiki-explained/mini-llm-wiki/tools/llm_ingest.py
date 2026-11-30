#!/usr/bin/env python3
"""Minimal ingest that calls the API directly, without Claude Code.

Usage: ANTHROPIC_API_KEY=... python tools/llm_ingest.py raw/papers/2024-graphrag.md
Idea: give the model the rules (CLAUDE.md) + the source + the index, and two tools:
read_page and write_page. The model decides which pages to change;
we only execute its tool calls, then run index / log / lint.
"""
import subprocess, sys
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
TOOLS = [
    {"name": "read_page", "description": "Read a wiki page; path is relative to wiki/, e.g. concepts/rag.md",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "write_page", "description": "Create or overwrite a whole wiki page (with frontmatter)",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                      "required": ["path", "content"]}},
]


def run_tool(name, args):
    p = (WIKI / args["path"]).resolve()
    if WIKI.resolve() not in p.parents:          # only wiki/ is writable; raw/ stays read-only
        return "refused: only wiki/ can be read or written"
    if name == "read_page":
        return p.read_text(encoding="utf-8") if p.exists() else "(page does not exist)"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(args["content"], encoding="utf-8")
    return f"wrote {args['path']}"


def ingest(raw_path):
    prep = subprocess.run([sys.executable, ROOT / "tools/wiki.py", "prep", raw_path],
                          capture_output=True, text=True).stdout
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": f"Ingest this source following the rules. Reply DONE when finished.\n\n{prep}"}]
    while True:
        reply = client.messages.create(model="claude-sonnet-5-5", max_tokens=8000,
                                       system=(ROOT / "CLAUDE.md").read_text(encoding="utf-8"),
                                       tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": reply.content})
        calls = [b for b in reply.content if b.type == "tool_use"]
        if not calls:
            break
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": c.id, "content": run_tool(c.name, c.input)} for c in calls]})
    for step in (["index"], ["log", "ingest", raw_path], ["lint"]):
        subprocess.run([sys.executable, ROOT / "tools/wiki.py", *step])


if __name__ == "__main__":
    ingest(sys.argv[1])
