---
title: RAPTOR (Sarthi et al., 2024)
type: source
summary: Recursively cluster and summarize chunks into a multi-level summary tree
sources: [raw/papers/2024-raptor.md]
updated: 2026-11-30
---

# RAPTOR (Sarthi et al., 2024)

- Problem: most retrieval methods fetch only short contiguous chunks and miss the whole document. (source: [[2024-raptor]])
- Method: recursively embed, cluster and summarize chunks, building a tree bottom-up with different levels of abstraction. See [[hierarchical-summary]].
- Results: state of the art on complex multi-step QA; with GPT-4, +20 points absolute accuracy on QuALITY. (source: [[2024-raptor]])
