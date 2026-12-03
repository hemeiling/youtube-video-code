"""python onto/cli.py validate | show TYPE ID | around TYPE ID PATH | act ACTION key=value ... | log"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import LOG, Ontology  # noqa: E402


def main(argv):
    onto = Ontology()
    cmd, args = argv[0], argv[1:]
    if cmd == "validate":
        problems = onto.validate()
        n = sum(len(v) for v in onto.objects.values())
        print(f"{n} objects, {len(onto.links)} link types, {len(problems)} problems")
        for p in problems:
            print("  -", p)
    elif cmd == "show":
        o = onto.get(*args)
        print(o, json.dumps(o._row, ensure_ascii=False))
    elif cmd == "around":
        t, i, path = args
        for o in onto.search_around(onto.get(t, i), path):
            print(o, json.dumps(o._row, ensure_ascii=False))
    elif cmd == "act":
        params = dict(a.split("=", 1) for a in args[1:])
        print(json.dumps(onto.act(args[0], **params)))
    elif cmd == "log":
        print(LOG.read_text() if LOG.exists() else "(empty)")


if __name__ == "__main__":
    main(sys.argv[1:])
