"""Tool-use loop: the model proposes, the ontology decides.

Live mode needs an Anthropic API key:   ANTHROPIC_API_KEY=... python agent/agent.py "Get Tunnel oven B running again"
Replay mode runs a fixed list of example proposals, no API needed, and leaves data/*.csv unchanged:   python agent/agent.py --replay
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tools import TOOLS, onto, run_tool  # noqa: E402

SYSTEM = ("You operate a cookie bakery through its ontology. Read objects and follow links to understand "
          "the situation. You can change things only with propose_action. If an action is refused, read the rule "
          "that refused it and fix the cause instead of retrying the same call.")

# Example proposals for replay mode — the kind of sequence an agent produces, including four mistakes.
REPLAY = [
    ("search_around", {"type": "Machine", "id": "M2", "path": "work_orders"}),
    ("propose_action", {"action": "set_machine_status", "params": {"machine": "M2", "status": "running"}}),
    ("propose_action", {"action": "assign_technician", "params": {"wo": "W1", "tech": "T2"}}),
    ("search_around", {"type": "Machine", "id": "M2", "path": "parts.supplier"}),
    ("propose_action", {"action": "close_work_order", "params": {"wo": "W1"}}),
    ("propose_action", {"action": "close_work_order", "params": {"wo": "W1"}}),
    ("propose_action", {"action": "assign_technician", "params": {"wo": "W2", "tech": "T3"}}),
    ("propose_action", {"action": "assign_technician", "params": {"wo": "W2", "tech": "T2"}}),
]


def replay():
    onto.persist = False   # replay works in memory, so every run starts from the same data
    for name, args in REPLAY:
        print(f"> {name} {json.dumps(args)}")
        print(f"  {json.dumps(run_tool(name, args), ensure_ascii=False)}")


def live(task):
    import anthropic
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]
    while True:
        reply = client.messages.create(model="claude-sonnet-5-5", max_tokens=2000, system=SYSTEM,
                                       tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": reply.content})
        calls = [b for b in reply.content if b.type == "tool_use"]
        if not calls:
            print("".join(b.text for b in reply.content if b.type == "text"))
            return
        results = []
        for c in calls:
            out = run_tool(c.name, c.input)
            print(f"> {c.name} {json.dumps(c.input)}\n  {json.dumps(out, ensure_ascii=False)}")
            results.append({"type": "tool_result", "tool_use_id": c.id, "content": json.dumps(out)})
        messages.append({"role": "user", "content": results})


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay"] or not os.environ.get("ANTHROPIC_API_KEY"):
        replay()
    else:
        live(" ".join(sys.argv[1:]))
