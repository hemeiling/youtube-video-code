# mini-ontology

A small, working ontology in the Palantir style: **objects, properties, links** (the nouns) and **actions** (the verbs), on top of plain CSV data, with an AI-agent layer that can only change the world through validated actions.

Domain: a small, fictional cookie bakery — machines (ovens, mixer, wrapper), work orders, technicians, parts, suppliers.

```
data/*.csv          raw rows from "source systems"
schema/ontology.yaml  object types, link types, action types (with rules)
onto/core.py        load rows → objects, follow links, run actions, audit log
onto/cli.py         validate · show · around · act · log
agent/tools.py      the only tools an AI agent gets
agent/agent.py      tool-use loop: the model proposes, the ontology decides
```
