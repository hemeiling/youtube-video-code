# Same AI Agent With and Without Memory

Code for the video [Same AI Agent With and Without Memory](https://www.youtube.com/watch?v=Myp8mPp0t5Y).

**Lumi** is a made-up AI math tutor. **Maya** is a made-up student with an algebra exam in six weeks. This folder runs her six weekly sessions with six builds of Lumi. Each build adds one kind of memory, and seven checks score it.

| Build | Adds | Idea from the video | Where |
|---|---|---|---|
| B0 | nothing (no memory) | baseline | - |
| B1 | episodic log, searched by topic | search over past sessions | [`EpisodicLog`](lumi/memory.py) |
| B2 | student profile, one current value per fact | consolidated facts (Mem0, AgentCore) | [`Profile`](lumi/memory.py) |
| B3 | teaching rules learned from what worked | procedural memory (LangMem) | [`TeachingRules`](lumi/memory.py) |
| B4 | forgetting curve, review when mastery decays | decay (TASA) | [`Decay`](lumi/memory.py) |
| B5 | governance: only quiz results change mastery; "forget" removes every copy | defense against memory poisoning (MINJA) | [`Profile(verified_only=True)`](lumi/memory.py), [`tutor.py`](lumi/tutor.py) |

The seven checks are in [`checks.py`](lumi/checks.py) and the six weeks in [`sessions.py`](lumi/sessions.py).

## Run it

Python 3.10+, standard library only. No API key needed.

```bash
cd 04-ai-memory
python demo.py B1     # one build's six weeks: plans, searches, memory writes -> out_demo_B1.txt
python run_all.py     # all six builds and the 7-check scoreboard           -> out_run_all.txt
```

Expected scoreboard: B0 1/7, B1 3/7, B2 3/7, B3 4/7, B4 5/7, B5 7/7.

## Notes

- The "model" is a set of plain rules, so every run is reproducible. It shows the mechanisms; it is not a benchmark of any real memory system.
- All memory here is token-level: plain records a person can read, edit and delete.
- One small fix after recording: when the episodic log's votes tied, the old code broke the tie by Python set order, which can change between runs. Ties now go to the most similar hit. The scores are the same. The only visible difference is B1's week-6 plan, which now also practices equations; the video's B1 terminal shows it without.
