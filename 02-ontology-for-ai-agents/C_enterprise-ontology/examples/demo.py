"""Run the whole loop on one request. The two answers at the bottom are example texts written for this
demo (one without the ontology, one with it); no model is called here."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eo.context import ContextResolver, PromptInjector  # noqa: E402
from eo.skills import discover  # noqa: E402
from eo.validator import OntologyValidator  # noqa: E402

ROLE, VERTICAL = "claims_manager", "insurance.pc.auto"
QUERY = "auto claim total loss over my authority what next"

r = ContextResolver("insurance", tenant="acme")

print("1) Domain after inheritance (insurance -> insurance.pc -> insurance.pc.auto + acme overlay)")
d = r.domain(VERTICAL)
print("   entities:", sorted(d["entities"]))
print("   loss_ratio range:", d["metrics"]["loss_ratio"]["healthy"], " combined_ratio range:", d["metrics"]["combined_ratio"]["healthy"])

print("\n2) Prompt context, Role > Domain > Interaction")
ctx = r.resolve(ROLE, VERTICAL)
for budget in (2000, 250):
    text, used, dropped = PromptInjector(budget).inject(ctx)
    print(f"   budget {budget}: used ~{used} tokens, dropped {dropped or 'nothing'}")

print("\n3) Tool discovery for:", QUERY)
ok, blocked = discover(r, QUERY, VERTICAL, ROLE, cap="claims")
for score, name, _ in ok:
    print(f"   {score:.3f}  {name}")
for _, name, why in blocked:
    print(f"   {name}: {why}")

v = OntologyValidator(r, VERTICAL)
ungrounded = {"terms": ["total_loss", "claim_severity_index"],
              "metrics": {"loss_ratio": 82, "combined_ratio": 99},
              "handoffs": [["claims_manager", "underwriter"]],
              "regulations": ["GDPR"]}
grounded = {"terms": ["total_loss", "loss_ratio"],
            "metrics": {"loss_ratio": 71, "combined_ratio": 94},
            "handoffs": [["claims_manager", "fraud_unit"]],
            "regulations": ["state insurance department rules"]}
for name, ans in (("without ontology", ungrounded), ("with ontology", grounded)):
    scores, issues = v.check(ans)
    print(f"\n4) Validate answer {name}:", json.dumps({k: round(s, 2) for k, s in scores.items()}))
    for i in issues:
        print("   -", i)
