# Ontology for AI Agents: A Deep Dive with Real Code

Code for the video [Ontology for AI Agents: A Deep Dive with Real Code (RDF, SHACL, Palantir-Style, 2026 Paper)](https://www.youtube.com/watch?v=i1RVn0tcOUM).

Three builds, from smallest to largest. Each folder has its saved output (`out_*.txt`), so you can compare your run with what the video shows.

| Build | Folder | What it shows |
|---|---|---|
| A | [`A_w3c-refund`](A_w3c-refund) | W3C-standard ontology (RDF + SHACL). An agent's proposed refund is validated in a sandbox before it runs: refunded twice → blocked, larger than the order total → blocked. |
| B | [`B_mini-ontology`](B_mini-ontology) | Palantir-style objects, links and actions on plain CSV data. The agent can only change things through validated actions, and every action is logged. |
| C | [`C_enterprise-ontology`](C_enterprise-ontology) | The three-layer enterprise ontology (Role, Domain, Interaction) from Luong Tuan (2026), arXiv:2604.00555, including an output-side validator. |

## Run it

Python 3.10+.

```bash
pip install rdflib pyshacl pyyaml

# A: W3C refund rules
cd A_w3c-refund
pyshacl -s rules.ttl bad.ttl      # -> out_pyshacl.txt
python agent_check.py             # -> out_agent.txt

# B: mini-ontology (replay mode needs no API key)
cd ../B_mini-ontology
python agent/agent.py --replay    # -> out_replay.txt

# C: enterprise ontology
cd ../C_enterprise-ontology
python examples/demo.py           # -> out_demo.txt
```

Build B's live mode calls Claude and needs `pip install anthropic` and an `ANTHROPIC_API_KEY`; without a key it falls back to replay.

The data, thresholds and companies in these examples are made up for teaching. They are not industry benchmarks.
