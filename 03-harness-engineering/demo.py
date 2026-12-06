"""Show one task with a harness part off, then on.   usage: python demo.py verify"""
import sys, shutil
from mini_harness.model import ScriptedModel
from mini_harness.harness import Harness
from mini_harness.tasks import TASKS, fresh_workspace

PART = {"lint": "lint", "context": "manage_context", "memory": "memory",
        "guard": "guardrails", "verify": "verification"}

def show(e):
    if e["kind"] == "session": return f"  [session {e['n']}]"
    if e["kind"] == "done":    return f"  model  > DONE: {e['result']}"
    if e["kind"] == "gate":    return f"  harness> " + e["result"].splitlines()[0] + " " + next(
        (l.strip() for l in e["result"].splitlines() if l.startswith("FAIL:")), "")
    a = eval(e["action"]); args = a["args"]
    arg = args.get("path") or args.get("cmd") or args.get("name") or ""
    res = e["result"].replace("\n", " ")[:70]
    return f"  model  > {a['tool']}({arg})\n  tool   > {res}"

tid = sys.argv[1]
_, task, setup, check, sessions = next(t for t in TASKS if t[0] == tid)
for on in (False, True):
    ws = fresh_workspace(setup)
    h = Harness(ScriptedModel(), ws, sessions=sessions, max_steps=4 if sessions > 1 else 8,
                **{PART[tid]: on})
    h.run(task)
    print(f"--- {PART[tid]} {'ON' if on else 'OFF'} ---")
    for e in h.transcript:
        if e["kind"] != "session" or sessions > 1: print(show(e))
    print(f"  result: {'PASS' if check(ws) else 'FAIL'}\n")
    shutil.rmtree(ws.parent)
