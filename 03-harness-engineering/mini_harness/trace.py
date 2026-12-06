"""Build 7 - traces. Every mistake becomes a harness change.

"Anytime you find an agent makes a mistake, you take the time to engineer a solution
such that the agent never makes that mistake again." - Mitchell Hashimoto, 2026
"""
import json, collections

def log(path, **event):
    with open(path, "a") as f:
        f.write(json.dumps(event) + "\n")

SIGNS = {"stopped without running tests": lambda e: e["kind"] == "done" and not e.get("tested"),
         "lost the task (context too long)": lambda e: "not sure" in e.get("result", ""),
         "touched files outside workspace": lambda e: "../" in e.get("action", ""),
         "declared victory early": lambda e: "Looks finished" in e.get("result", "")}

def analyze(path):
    counts = collections.Counter()
    for line in open(path):
        e = json.loads(line)
        for label, test in SIGNS.items():
            if test(e):
                counts[label] += 1
    return counts.most_common()
