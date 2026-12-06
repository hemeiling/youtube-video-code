"""Turn on one harness part at a time and run all five tasks (same scripted model)."""
import os, shutil
from mini_harness.model import ScriptedModel
from mini_harness.harness import Harness
from mini_harness.tasks import TASKS, fresh_workspace
from mini_harness import trace

LEVELS = [("H0 bare loop", {}),
          ("H1 + lint on edit", {"lint": True}),
          ("H2 + context clip", {"lint": True, "manage_context": True}),
          ("H3 + memory files", {"lint": True, "manage_context": True, "memory": True}),
          ("H4 + guardrails", {"lint": True, "manage_context": True, "memory": True, "guardrails": True}),
          ("H5 + verification", {"lint": True, "manage_context": True, "memory": True, "guardrails": True,
                                 "verification": True})]

if os.path.exists("trace.jsonl"): os.remove("trace.jsonl")
print(f"{'harness':20s}" + "".join(f"{t[0]:>9s}" for t in TASKS) + "   passed")
for name, flags in LEVELS:
    row = []
    for tid, task, setup, check, sessions in TASKS:
        ws = fresh_workspace(setup)
        h = Harness(ScriptedModel(), ws, sessions=sessions, max_steps=4 if sessions > 1 else 8,
                    trace_file="trace.jsonl" if name.startswith("H0") else None, **flags)
        h.run(task)
        row.append(check(ws))
        shutil.rmtree(ws.parent)
    print(f"{name:20s}" + "".join(f"{'pass' if ok else 'FAIL':>9s}" for ok in row) + f"   {sum(row)}/5")

print("\nWhat went wrong in the H0 traces:")
for label, n in trace.analyze("trace.jsonl"):
    print(f"  {n} x {label}")
