# Push-T imitation experiments (2026-12-09)

Data: `lerobot/pusht_keypoints` (206 human demonstrations, 25,650 frames). Simulator: `gym-pusht`. CPU only (2 cores).
Each cell is 3 training seeds, each tested on the same 50 episodes. Success = at least 95% of the target covered.

| Experiment | Success per seed | Mean success | Mean target covered |
|---|---|---|---|
| One step at a time (60k steps, width 768, same budget as below) | 4, 10, 6 | 7% | 55% |
| One step at a time, small budget (20k steps, width 512) | 0, 0, 0 | 0% | 10% |
| 16-step chunks, averaging (60k steps, width 768) | 6, 6, 12 | 8% | 57% |
| 16-step chunks, flow matching (same budget) | 36, 56, 36 | 43% | 90% |
| Flow matching + sensor noise, 5 px | 18, 20, 16 | 18% | 83% |
| Flow matching + sensor noise, 10 px | 2, 4, 0 | 2% | 67% |
| Flow matching, block starts at the table edge | 26, 22, 18 | 22% | 71% |

Notes
- With a matched budget, one-step and 16-step averaging score about the same (55% vs 57% coverage): chunking alone did not help here. The earlier 0% for one-step came from the smaller budget.
- Single-seed side runs: averaging with 8-step chunks 10% / 53%; averaging with 16-step chunks at 20k steps 22% / 64% (better than the 60k run; not diagnosed).
- Noise is Gaussian, added to the 18 observed coordinates on a 512-pixel table.
- Rerun: `./run_seed.sh <seed>`; every run appends to `results.jsonl`.
