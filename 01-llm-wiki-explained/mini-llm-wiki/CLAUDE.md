# CLAUDE.md — rules for this wiki (the schema)

Topic of this wiki: **how AI remembers and organizes knowledge** (RAG, knowledge graphs, memory).
You (the AI) maintain the wiki. I (the human) choose sources, ask questions and make judgments.

## Folders
- `raw/`             original sources. **Read-only. Never modify.**
- `wiki/sources/`    one summary page per source
- `wiki/concepts/`   concept pages (e.g. RAG, knowledge graph)
- `wiki/entities/`   systems, people, organizations (e.g. GraphRAG)
- `wiki/syntheses/`  comparisons, overviews, good answers to questions
- `wiki/index.md`    the index (built by `tools/wiki.py index`, never edit by hand)
- `wiki/log.md`      the log, append-only

## Page format
Every page starts with frontmatter:
```
---
title: Page title
type: source | concept | entity | synthesis
summary: one-line summary (used in the index)
sources: [raw/papers/xxx.md, ...]   # at least one, must be a real raw file
updated: YYYY-MM-DD
---
```
- File names: lowercase, hyphens, e.g. `concepts/knowledge-graph.md`
- Links are written `[[file-name-without-extension]]`, e.g. `[[knowledge-graph]]`
- Every number and claim gets a source: `(source: [[2024-graphrag]])`
- If unsure, put it under `## To verify`. Never make things up.

## Ingest workflow
1. Run `python tools/wiki.py prep raw/...` and read the source, index and related pages it prints
2. Tell me the key points in three sentences; wait for what I want emphasized
3. Write the `sources/` summary page
4. Update or create the related concept / entity pages (usually 3–10); if old and new claims conflict, keep both and note it
5. Run `python tools/wiki.py index` to rebuild the index
6. Run `python tools/wiki.py log ingest "source title"`
7. Run `python tools/wiki.py lint` and fix problems until it reports 0

## Query workflow
1. Read `wiki/index.md` first; use `python tools/wiki.py search "keywords"` if needed
2. Answer only from wiki pages, and cite the pages you used
3. Save good answers as new `syntheses/` pages and log them

## Lint
After every 5 ingests, or when I say "lint", run lint and also look for: contradictions, claims superseded by newer sources, concepts that deserve their own page.
