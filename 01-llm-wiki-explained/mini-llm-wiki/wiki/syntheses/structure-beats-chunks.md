---
title: Q&A: where plain RAG falls short, and how each method fixes it
type: synthesis
summary: What five papers share: organize knowledge into structure before the question arrives
sources: [raw/papers/2020-rag.md, raw/papers/2024-raptor.md, raw/papers/2024-graphrag.md, raw/papers/2024-hipporag.md, raw/papers/2025-amem.md]
updated: 2026-11-30
---

# Q&A: where plain RAG falls short, and how each method fixes it

**Question**: where does plain [[rag]] fall short, and which methods add structure on top of it?

| Weakness | Fix | Structure |
|---|---|---|
| Short chunks miss the whole document (source: [[2024-raptor]]) | [[raptor]] | summary tree [[hierarchical-summary]] |
| Fails on global questions (source: [[2024-graphrag]]) | [[graphrag]] | graph + community summaries [[global-questions]] |
| Multi-hop needs repeated retrieval (source: [[2024-hipporag]]) | [[hipporag]] | graph + Personalized PageRank [[multi-hop-qa]] |
| Retrieved results never accumulate (source: [[2020-rag]]) | [[a-mem]] | linked notes that update [[zettelkasten]] |

**Conclusion**: they all move the organizing work from question time to the moment a source arrives. That is the LLM Wiki idea.
