"""Output-side coupling — the part the paper proposes but has not built.
Check an agent's answer against the same ontology that shaped its input:
  1. terms it uses are defined in Domain.entities          (terminology)
  2. metric values fall inside Domain.metrics ranges       (metric accuracy)
  3. handoffs it recommends exist in Interaction.handoffs  (workflow)
  4. regulations it cites are in Domain.governance         (compliance)
The agent's answer is structured: {"terms": [...], "metrics": {name: value}, "handoffs": [[from, to]], "regulations": [...]}"""


class OntologyValidator:
    def __init__(self, resolver, vertical):
        self.d = resolver.domain(vertical)
        self.handoffs = {(h["from"], h["to"]) for h in resolver.onto["interaction"]["handoffs"]}

    def check(self, answer):
        issues, scores = [], {}
        terms = answer.get("terms", [])
        ok = [t for t in terms if t in self.d.get("entities", {}) or t in self.d.get("metrics", {})]
        issues += [f"undefined term: {t}" for t in terms if t not in ok]
        scores["terminology"] = len(ok) / len(terms) if terms else 1.0

        good = 0
        for m, v in answer.get("metrics", {}).items():
            rng = self.d.get("metrics", {}).get(m)
            if rng is None:
                issues.append(f"unknown metric: {m}")
            elif not rng["healthy"][0] <= v <= rng["healthy"][1]:
                issues.append(f"{m}={v}{rng['unit']} outside {rng['healthy']} -> flag, don't call it healthy")
            else:
                good += 1
        n = len(answer.get("metrics", {}))
        scores["metrics_in_range"] = good / n if n else 1.0

        hs = [tuple(h) for h in answer.get("handoffs", [])]
        issues += [f"no such handoff: {a} -> {b}" for a, b in hs if (a, b) not in self.handoffs]
        scores["workflow"] = sum((h in self.handoffs) for h in hs) / len(hs) if hs else 1.0

        frameworks = self.d.get("governance", {}).get("frameworks", [])
        regs = answer.get("regulations", [])
        issues += [f"regulation not in ontology: {r}" for r in regs if r not in frameworks]
        scores["compliance"] = sum(r in frameworks for r in regs) / len(regs) if regs else 1.0
        return scores, issues
