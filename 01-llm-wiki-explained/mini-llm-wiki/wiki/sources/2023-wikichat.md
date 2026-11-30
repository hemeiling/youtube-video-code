---
title: WikiChat (Semnani et al., 2023)
type: source
summary: A chatbot grounded on Wikipedia that almost never hallucinates
sources: [raw/papers/2023-wikichat.md]
updated: 2026-11-30
---

# WikiChat (Semnani et al., 2023)

- Method: generate a response, keep only the facts grounded in the corpus, then add retrieved information. (source: [[2023-wikichat]])
- Corpus: English [[wikipedia]].
- Results: 97.3% factual accuracy in simulated conversations; beats GPT-4 by 3.9%, 38.6% and 51.0% on head, tail and recent knowledge. (source: [[2023-wikichat]])
- With real users on recent topics: 97.9% factual accuracy, 55.0% better than GPT-4. (source: [[2023-wikichat]])
- The GPT-4 system was distilled into a 7B LLaMA model to cut latency and cost.
