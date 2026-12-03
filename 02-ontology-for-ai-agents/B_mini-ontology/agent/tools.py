"""The only tools an AI agent gets. It can read objects and follow links, but it can change
the world only by proposing an action — and the ontology's rules decide."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "onto"))
from core import Ontology  # noqa: E402

onto = Ontology()

TOOLS = [
    {"name": "describe_ontology",
     "description": "List object types, their properties, link names and the actions you may propose, with their rules.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "get_object",
     "description": "Read one object by type and id.",
     "input_schema": {"type": "object", "properties": {"type": {"type": "string"}, "id": {"type": "string"}},
                      "required": ["type", "id"]}},
    {"name": "search_around",
     "description": "Follow links from an object, e.g. path 'parts.supplier' from a Machine.",
     "input_schema": {"type": "object", "properties": {"type": {"type": "string"}, "id": {"type": "string"},
                      "path": {"type": "string"}}, "required": ["type", "id", "path"]}},
    {"name": "propose_action",
     "description": "Propose an action from the ontology. It runs only if every rule passes; otherwise you get the rule that refused it.",
     "input_schema": {"type": "object", "properties": {"action": {"type": "string"}, "params": {"type": "object"}},
                      "required": ["action", "params"]}},
]


def run_tool(name, args):
    if name == "describe_ontology":
        return {"object_types": {t: list(s["properties"]) for t, s in onto.types.items()},
                "links": onto.links, "actions": onto.actions}
    if name == "get_object":
        return onto.get(args["type"], args["id"])._row
    if name == "search_around":
        return [o._row for o in onto.search_around(onto.get(args["type"], args["id"]), args["path"])]
    if name == "propose_action":
        if args["action"] not in onto.actions:
            return {"ok": False, "refused_by": f"unknown action {args['action']!r}"}
        return onto.act(args["action"], **args["params"])
    return {"error": f"unknown tool {name}"}
