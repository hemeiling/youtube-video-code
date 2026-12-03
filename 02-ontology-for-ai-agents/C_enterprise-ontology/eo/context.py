"""Input-side coupling: resolve the ontology for one request, then pack it into the prompt.

ContextResolver: industry ontology + tenant overlay, child vertical inherits from its ancestors (prefix match).
PromptInjector:  serialize Role > Domain > Interaction under a token budget; cut the lowest priority first.
"""
import copy
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = deep_merge(out.get(k, {}), v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


class ContextResolver:
    def __init__(self, industry="insurance", tenant=None):
        self.onto = yaml.safe_load((ROOT / "ontology" / f"{industry}.yaml").read_text())
        if tenant:
            self.onto = deep_merge(self.onto, yaml.safe_load((ROOT / "tenants" / f"{tenant}.yaml").read_text()))

    def domain(self, vertical):
        """Merge every ancestor of the vertical, parent first, so children override."""
        parts = vertical.split(".")
        merged = {}
        for i in range(1, len(parts) + 1):
            merged = deep_merge(merged, self.onto["domain"]["verticals"].get(".".join(parts[:i]), {}))
        return merged

    def resolve(self, role, vertical):
        handoffs = [h for h in self.onto["interaction"]["handoffs"] if role in (h["from"], h["to"])]
        return {
            "role": {role: self.onto["roles"][role]},
            "domain": {vertical: self.domain(vertical)},
            "interaction": {"handoffs": handoffs,
                            "escalation": {role: self.onto["interaction"]["escalation"].get(role)}},
        }


def tokens(text):
    return max(1, len(text) // 4)          # rough: ~4 characters per token


class PromptInjector:
    PRIORITY = ["role", "domain", "interaction"]

    def __init__(self, budget=2000):
        self.budget = budget

    def inject(self, ctx):
        blocks, used, dropped = [], 0, []
        for layer in self.PRIORITY:
            text = f"## {layer.upper()}\n" + yaml.safe_dump(ctx[layer], sort_keys=False, allow_unicode=True)
            room = self.budget - used
            if room <= 0:
                dropped.append(layer)
            elif tokens(text) <= room:
                blocks.append(text)
                used += tokens(text)
            else:                                   # cut this layer to fit, drop everything below it
                blocks.append(text[: room * 4] + "\n...[truncated]")
                used = self.budget
                dropped.append(layer + " (partly)")
        return "\n".join(blocks), used, dropped
