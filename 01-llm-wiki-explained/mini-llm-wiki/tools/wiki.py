#!/usr/bin/env python3
"""mini LLM Wiki tools: the bookkeeping script the AI calls.

The AI (Claude Code / Codex) reads sources and writes pages.
This script does the jobs that need no intelligence but must be right every time:
  prep   build context for one ingest (full source + index + related pages)
  index  rebuild wiki/index.md from every page's frontmatter
  log    append one entry to wiki/log.md
  lint   health check: broken links, orphans, missing sources, missing pages
  search BM25 full-text search over the wiki
  graph  export the page link graph to wiki/graph.json
"""
import json, math, re, sys, datetime
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI, RAW = ROOT / "wiki", ROOT / "raw"
LINK = re.compile(r"\[\[([^\]|#]+)")
SKIP = {"index", "log"}


def pages():
    """All wiki pages as {name: Path}; name is the file name without .md."""
    return {p.stem: p for p in WIKI.rglob("*.md") if p.stem not in SKIP}


def front(path):
    """Read frontmatter; return (dict, body)."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        head, _, text = text[3:].partition("\n---")
        for line in head.strip().splitlines():
            k, _, v = line.partition(":")
            v = v.strip()
            if v.startswith("["):
                v = [x.strip() for x in v.strip("[]").split(",") if x.strip()]
            meta[k.strip()] = v
    return meta, text


def links(path):
    return set(LINK.findall(front(path)[1]))


# ---------- index ----------
ORDER = [("concept", "Concepts"), ("entity", "Entities"),
         ("synthesis", "Syntheses"), ("source", "Sources")]


def cmd_index():
    groups = defaultdict(list)
    for name, p in sorted(pages().items()):
        m, _ = front(p)
        groups[m.get("type", "other")].append(
            f"- [[{name}]] — {m.get('summary', '')}  ·  {len(m.get('sources', []))} source(s)")
    out = [f"# Index\n\n{len(pages())} pages · updated {datetime.date.today()}\n"]
    for key, label in ORDER:
        if groups[key]:
            out.append(f"\n## {label}({len(groups[key])})\n" + "\n".join(groups[key]))
    (WIKI / "index.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"index.md rebuilt: {len(pages())} pages")


# ---------- log ----------
def cmd_log(op, title):
    line = f"\n## [{datetime.date.today()}] {op} | {title}\n"
    with open(WIKI / "log.md", "a", encoding="utf-8") as f:
        f.write(line)
    print(line.strip())


# ---------- lint ----------
def cmd_lint():
    ps, problems = pages(), []
    inbound = Counter()
    wanted = Counter()
    index_text = (WIKI / "index.md").read_text(encoding="utf-8") if (WIKI / "index.md").exists() else ""
    for name, p in ps.items():
        m, _ = front(p)
        for target in links(p):
            if target in ps:
                inbound[target] += 1
            else:
                wanted[target] += 1
                problems.append(("broken-link", name, f"links to missing page [[{target}]]"))
        srcs = m.get("sources", [])
        if not srcs:
            problems.append(("no-source", name, "frontmatter has no sources"))
        for s in srcs:
            if not (ROOT / s).exists():
                problems.append(("no-source", name, f"source file not found: {s}"))
        if not m.get("summary"):
            problems.append(("no-summary", name, "no summary, cannot be indexed"))
        if f"[[{name}]]" not in index_text:
            problems.append(("not-indexed", name, "run index to rebuild"))
    for name in ps:
        if inbound[name] == 0 and front(ps[name])[0].get("type") != "source":
            problems.append(("orphan", name, "no page links here"))
    for target, n in wanted.items():
        if n >= 2:
            problems.append(("missing-page", target, f"linked from {n} pages but does not exist"))
    for kind, name, msg in sorted(problems):
        print(f"[{kind}] {name}: {msg}")
    print(f"\nlint done: {len(ps)} pages, {len(problems)} problems")
    return len(problems)


# ---------- search (BM25) ----------
def tokens(text):
    text = text.lower()
    words = re.findall(r"[a-z0-9]+", text)
    han = re.findall(r"[\u4e00-\u9fff]", text)
    return words + [a + b for a, b in zip(han, han[1:])]  # CJK text: overlapping two-character chunks


def cmd_search(query, k=5):
    ps = pages()
    docs = {n: tokens(p.read_text(encoding="utf-8")) for n, p in ps.items()}
    avg = sum(map(len, docs.values())) / max(len(docs), 1)
    df = Counter(t for d in docs.values() for t in set(d))
    scores = {}
    for n, d in docs.items():
        tf, s = Counter(d), 0.0
        for t in tokens(query):
            if t in tf:
                idf = math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf[t] * 2.2 / (tf[t] + 1.2 * (0.25 + 0.75 * len(d) / avg))
        if s:
            scores[n] = s
    for n, s in sorted(scores.items(), key=lambda x: -x[1])[:k]:
        print(f"{s:6.2f}  [[{n}]]  {front(ps[n])[0].get('summary', '')}")


# ---------- prep ----------
def cmd_prep(raw_path):
    src = (ROOT / raw_path).read_text(encoding="utf-8")
    print("=== SOURCE ===\n" + src)
    idx = WIKI / "index.md"
    print("=== CURRENT INDEX ===\n" + (idx.read_text(encoding="utf-8") if idx.exists() else "(empty)"))
    print("=== POSSIBLY RELATED PAGES ===")
    cmd_search(src[:600], k=8)


# ---------- graph ----------
def cmd_graph():
    ps = pages()
    nodes = [{"id": n, "type": front(p)[0].get("type", "")} for n, p in ps.items()]
    edges = [{"from": n, "to": t} for n, p in ps.items() for t in links(p) if t in ps]
    (WIKI / "graph.json").write_text(json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False, indent=1))
    print(f"graph.json: {len(nodes)} nodes, {len(edges)} links")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    fn = {"index": cmd_index, "log": cmd_log, "lint": cmd_lint, "search": cmd_search,
          "prep": cmd_prep, "graph": cmd_graph}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    sys.exit(1 if fn(*args) else 0) if cmd == "lint" else fn(*args)
