"""mini-ontology core: rows become objects, foreign keys become links, and every change goes through an action."""
import csv, datetime, json, re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "log.jsonl"


def snake_plural(type_name):
    s = re.sub(r"(?<!^)(?=[A-Z])", "_", type_name).lower()
    return s + "s"


class Obj:
    """One real-world thing. Properties come from its row; links are followed on demand."""

    def __init__(self, onto, type_name, row):
        self._onto, self._type, self._row = onto, type_name, row

    @property
    def id(self):
        return self._row[self._onto.types[self._type]["primary_key"]]

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if name in self._row:
            return self._onto.cast(self._type, name, self._row[name])
        return self._onto.follow(self, name)

    def set(self, name, value):
        self._row[name] = str(value).lower() if isinstance(value, bool) else str(value)

    def __repr__(self):
        return f"{self._type}({self.id})"


class Ontology:
    def __init__(self, schema_path=ROOT / "schema" / "ontology.yaml", persist=True):
        self.persist = persist   # False: apply actions in memory only (no CSV write-back, no log file)
        self.schema = yaml.safe_load(Path(schema_path).read_text())
        self.types = self.schema["object_types"]
        self.links = self.schema["link_types"]
        self.actions = self.schema["action_types"]
        self.objects = {}
        for t, spec in self.types.items():
            with open(ROOT / spec["source"], newline="") as f:
                rows = list(csv.DictReader(f))
            self.objects[t] = {r[spec["primary_key"]]: Obj(self, t, r) for r in rows}

    # ---------- properties ----------
    def cast(self, type_name, prop, raw):
        kind = self.types[type_name]["properties"].get(prop, "string")
        if kind == "integer":
            return int(raw)
        if kind == "boolean":
            return raw.strip().lower() == "true"
        return raw

    def validate(self):
        """Check every property against its declared type and every link against an existing object."""
        problems = []
        for t, spec in self.types.items():
            for obj in self.objects[t].values():
                for prop, kind in spec["properties"].items():
                    v = obj._row.get(prop, "")
                    if isinstance(kind, dict) and v not in kind["enum"]:
                        problems.append(f"{obj}.{prop}={v!r} not in {kind['enum']}")
                    elif kind == "integer" and not v.lstrip("-").isdigit():
                        problems.append(f"{obj}.{prop}={v!r} is not an integer")
                    elif kind == "date":
                        try:
                            datetime.date.fromisoformat(v)
                        except ValueError:
                            problems.append(f"{obj}.{prop}={v!r} is not a date")
        for link in self.links:
            for obj in self.objects[link["from"]].values():
                key = obj._row.get(link["via"], "")
                if key and key not in self.objects[link["to"]]:
                    problems.append(f"{obj} links to missing {link['to']}({key})")
        return problems

    # ---------- links ----------
    def follow(self, obj, name):
        for link in self.links:
            if link["from"] == obj._type and link["to"].lower() == name:      # forward: wo.machine
                key = obj._row.get(link["via"], "")
                return self.objects[link["to"]].get(key)
            if link["to"] == obj._type and snake_plural(link["from"]) == name:  # reverse: machine.work_orders
                return [o for o in self.objects[link["from"]].values() if o._row.get(link["via"]) == obj.id]
        raise AttributeError(f"{obj._type} has no property or link called {name!r}")

    def get(self, type_name, obj_id):
        return self.objects[type_name][obj_id]

    def search_around(self, obj, path):
        """Follow a dotted link path, e.g. machine -> parts -> supplier."""
        frontier = [obj]
        for step in path.split("."):
            nxt = []
            for o in frontier:
                r = getattr(o, step)
                nxt += r if isinstance(r, list) else ([r] if r else [])
            frontier = nxt
        return frontier

    # ---------- actions ----------
    def act(self, action, **params):
        spec = self.actions[action]
        env = {}
        for p, ptype in spec["params"].items():
            v = params[p]
            env[p] = self.get(ptype, v) if ptype in self.types else v
        safe = {"any": any, "all": all, "len": len}
        for rule in spec["rules"]:
            if not eval(rule, {"__builtins__": safe}, env):
                self._log(action, params, ok=False, reason=rule)
                return {"ok": False, "refused_by": rule}
        changed = []
        for edit in spec["edits"]:
            target, expr = [s.strip() for s in edit.split("=", 1)]
            *path, prop = target.split(".")
            obj = eval(".".join(path), {"__builtins__": safe}, env)
            obj.set(prop, eval(expr, {"__builtins__": safe}, env))
            changed.append((obj, prop))
        self._save({o._type for o, _ in changed})
        self._log(action, params, ok=True, edits=[f"{o}.{p}" for o, p in changed])
        return {"ok": True, "edited": [f"{o}.{p}" for o, p in changed]}

    def _save(self, type_names):
        """Write back to the source system (here: the CSV files)."""
        if not self.persist:
            return
        for t in type_names:
            rows = [o._row for o in self.objects[t].values()]
            with open(ROOT / self.types[t]["source"], "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)

    def _log(self, action, params, **result):
        if not self.persist:
            return
        entry = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "action": action, "params": params, **result}
        with open(LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")
