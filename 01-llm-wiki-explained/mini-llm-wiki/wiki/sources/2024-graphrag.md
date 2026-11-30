---
title: GraphRAG (Edge et al., 2024)
type: source
summary: Build an entity knowledge graph, pre-write community summaries, answer global questions
sources: [raw/papers/2024-graphrag.md]
updated: 2026-11-30
---

# GraphRAG (Edge et al., 2024)

- Problem: plain RAG fails on [[global-questions]] such as "what are the main themes in this dataset?" (source: [[2024-graphrag]])
- Indexing in two stages: (1) an LLM extracts an entity [[knowledge-graph]] from the documents; (2) it pre-writes a summary for every community of closely related entities.
- Answering: each community summary produces a partial answer; partial answers are summarized into the final answer.
- Results: on datasets around 1 million tokens, answers are substantially more comprehensive and diverse than conventional RAG. (source: [[2024-graphrag]])
