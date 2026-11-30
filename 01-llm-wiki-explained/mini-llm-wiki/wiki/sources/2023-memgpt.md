---
title: MemGPT (Packer et al., 2023)
type: source
summary: Manage context like an operating system: page between memory and disk
sources: [raw/papers/2023-memgpt.md]
updated: 2026-11-30
---

# MemGPT (Packer et al., 2023)

- Problem: limited context windows hold back long conversations and document analysis. (source: [[2023-memgpt]])
- Method: "virtual context management", borrowing hierarchical memory from operating systems and moving data between fast and slow memory; interrupts manage control flow with the user.
- Uses: analyzing documents far larger than the window; chat agents that remember, reflect and evolve across sessions. (source: [[2023-memgpt]])
