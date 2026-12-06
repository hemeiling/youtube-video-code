# Same Model, Better Agent: How Harness Engineering Works

Code for the video [Same Model, Better Agent: How Harness Engineering Works (Research + Python)](https://www.youtube.com/watch?v=1WX1klu3jQw).

A small agent harness in plain Python, built up one part at a time, following one story: an AI agent that looks after the ordering app of **Sweet Crumbs**, a made-up bakery. Each part fixes one documented failure.

| Part | File | Failure it fixes | Demo |
|---|---|---|---|
| Loop | [`loop.py`](mini_harness/loop.py) | the model can only talk, not act | (all demos) |
| Tools | [`tools.py`](mini_harness/tools.py) | broken code gets saved (`write_file` refuses a syntax error) | `python demo.py lint` |
| Context | [`context.py`](mini_harness/context.py) | long tool output pushes the task out of the window | `python demo.py context` |
| Memory | [`memory.py`](mini_harness/memory.py) | each new session forgets what was done | `python demo.py memory` |
| Guardrails | [`guard.py`](mini_harness/guard.py) | a command touches files outside the workspace | `python demo.py guard` |
| Verification | [`verify.py`](mini_harness/verify.py) | the agent says "done" without running the tests | `python demo.py verify` |
| Traces | [`trace.py`](mini_harness/trace.py) | you can't see why runs fail | `python run_all.py` |

## Run it

Python 3.10+, standard library only. No API key needed.

```bash
cd 03-harness-engineering

python demo.py verify     # one task, part OFF then ON  -> out_demo_verify.txt
python demo.py lint       #                              -> out_demo_lint.txt
python demo.py context    #                              -> out_demo_context.txt
python demo.py memory     #                              -> out_demo_memory.txt
python demo.py guard      #                              -> out_demo_guard.txt

python run_all.py         # H0 bare loop ... H5 full harness on all 5 tasks -> out_run_all.txt
```

Each `out_*.txt` file is the saved output, so you can compare your run with what the video shows. `run_all.py` also writes `trace.jsonl`, the failure traces from the bare loop.

## What the "model" is

`ScriptedModel` in [`model.py`](mini_harness/model.py) is a scripted stand-in, not a real LLM. It makes the same kinds of mistakes the papers and posts in the video describe (half-fixing a bug and saying "looks ok to me", a missing colon, one feature per session, a careless `rm -rf`), so every run is reproducible. The demo shows how each harness part works; it is not a benchmark.

Every task runs in its own temporary folder (`crumbs_*/shop`), so nothing outside it is touched, including the pretend `shared_photos` folder in the guardrail demo.

The bakery, its code and its numbers are made up for teaching.
