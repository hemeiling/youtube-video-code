---
title: Retrieval-augmented generation (RAG)
type: concept
summary: Retrieve relevant chunks at question time, then let the model answer
sources: [raw/papers/2020-rag.md, raw/papers/2023-wikichat.md, raw/papers/2024-raptor.md, raw/papers/2024-graphrag.md]
updated: 2026-11-30
---

# Retrieval-augmented generation (RAG)

**Definition**: at question time, retrieve relevant passages from external sources, then let the model generate an answer from them. (source: [[2020-rag]])

**What it fixes**: knowledge no longer has to live in the weights; sources can be swapped; answers can cite provenance. See [[parametric-memory]].

**Property**: every question retrieves and stitches from scratch; retrieved results are not saved or organized.

## Related
- The first knowledge base: [[wikipedia]]

- Improvement: [[wikichat]] checks every claim for grounding after retrieval. (source: [[2023-wikichat]])

- Limitation: retrieves only short contiguous chunks and misses the whole document; [[raptor]] adds a summary tree. (source: [[2024-raptor]])

- Limitation: fails on [[global-questions]]; [[graphrag]] adds a graph and community summaries. (source: [[2024-graphrag]])

## Syntheses
- [[structure-beats-chunks]]: where plain RAG falls short and how each method fixes it
