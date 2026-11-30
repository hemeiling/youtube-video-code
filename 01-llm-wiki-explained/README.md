# 01 · LLM Wiki, Explained

▶️ https://www.youtube.com/watch?v=WD4PHoXj2Dg

## `mini-llm-wiki/`: the code from the video

A minimal LLM Wiki, following Andrej Karpathy's LLM Wiki pattern. The AI maintains a wiki of linked Markdown pages as new sources arrive.

- `CLAUDE.md`: the schema (the rules the agent follows when it ingests a source)
- `raw/papers/`: the 8 paper abstracts used as sources
- `wiki/`: the pages the agent wrote (sources, entities, concepts, syntheses), plus `index.md`, `log.md` and `graph.json`
- `tools/wiki.py`: `prep` / `index` / `log` / `lint` / `search` / `graph`, the parts that code does instead of the AI
- `tools/llm_ingest.py`: a direct-API version of ingest (not run in the video)

```bash
cd mini-llm-wiki
python tools/wiki.py index      # rebuild wiki/index.md
python tools/wiki.py lint       # broken links, orphans, missing sources
python tools/wiki.py search "graph rag"
python tools/wiki.py graph      # rebuild wiki/graph.json
```
