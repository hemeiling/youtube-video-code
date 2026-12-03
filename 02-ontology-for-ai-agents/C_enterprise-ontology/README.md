# enterprise-ontology

A hands-on build of the three-layer enterprise ontology from
*Ontology-Constrained Neural Reasoning in Enterprise Agentic Systems* (Luong Tuan, 2026, arXiv:2604.00555):

- **Role** — who the agent is acting as: decision patterns, KPIs, style, expertise, approval authority
- **Domain** — what words and numbers mean: verticals (with inheritance), entities and formulas, metric ranges, governance
- **Interaction** — how work moves: handoffs, approval chains, escalation

…plus the four couplings the paper describes, including the output-side validator it only proposes:

| file | what it does |
|---|---|
| `ontology/insurance.yaml` | one industry, all three layers |
| `tenants/acme.yaml` | a customer's overlay on top of the industry ontology |
| `eo/context.py` | ContextResolver + PromptInjector (priority Role > Domain > Interaction, token budget) |
| `eo/skills.py` | tool discovery score + governance filter |
| `eo/validator.py` | OntologyValidator: terms, metric ranges, handoffs, regulations |
| `examples/demo.py` | runs everything on example answers |

Example thresholds in the YAML are illustrative, not industry benchmarks.
