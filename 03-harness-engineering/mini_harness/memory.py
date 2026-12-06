"""Build 4 - memory across sessions. Each new session starts with an empty context.

Anthropic, "Effective harnesses for long-running agents" (Young, 2025): an initializer
writes a feature list (JSON, every feature failing) and a progress file; each later
session reads them, does ONE feature, and may only flip its "passes" field.
"""
import json, pathlib

FEATURES = ["sales_tax", "delivery_fee", "gift_card"]

class Memory:
    def __init__(self, workspace):
        self.file = pathlib.Path(workspace) / "feature_list.json"

    def initialize(self):                                  # run once, by the first session
        if not self.file.exists():
            self.file.write_text(json.dumps([{"name": n, "passes": False} for n in FEATURES]))

    def briefing(self):                                    # pasted into every new session
        return f"feature_list.json (only change 'passes'):\n{self.file.read_text()}"

    def mark_passing(self, name):
        data = json.loads(self.file.read_text())
        for f in data:
            if f["name"] == name:
                f["passes"] = True
        self.file.write_text(json.dumps(data))
        return f"marked {name} as passing.\n{self.briefing()}"
