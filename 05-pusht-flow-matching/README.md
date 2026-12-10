# Push-T on two CPU cores: one step vs chunking vs flow matching

Code and raw results for the video "I Trained a Robot Policy on 2 CPU Cores" (link to be added when the video is published).

Three small imitation-learning policies are trained on 206 public human demonstrations of the Push-T task and tested in the `gym-pusht` simulator. No GPU is needed.

## Results

Three training seeds per row, each tested on the same 50 episodes. Success means at least 95% of the target is covered.

| Policy | Mean success | Mean target covered |
|---|---|---|
| One step at a time | 7% | 55% |
| 16-step chunks, averaging (MSE) | 8% | 57% |
| 16-step chunks, flow matching | 43% | 90% |
| Flow matching + 5 px sensor noise | 18% | 83% |
| Flow matching + 10 px sensor noise | 2% | 67% |
| Flow matching, block starts at the table edge | 22% | 71% |

Per-seed numbers and side runs are in [`RESULTS.md`](RESULTS.md); every run is one line in [`results.jsonl`](results.jsonl).

## Run it

```bash
pip install -r requirements.txt   # for CPU-only torch: pip install torch --index-url https://download.pytorch.org/whl/cpu
python get_data.py                # downloads lerobot/pusht_keypoints into data_kp/

# one policy
python exp.py --kind mse  --H 1  --steps 60000 --ema 0.999 --width 768 --seed 0 --tag mse_h1_big_s0
python exp.py --kind mse  --H 16 --steps 60000 --ema 0.999 --width 768 --seed 0 --tag mse_h16_big_s0
python exp.py --kind flow --H 16 --steps 60000 --ema 0.999 --width 768 --seed 0 --tag flow_h16_big_s0

# robustness tests on a trained flow policy
python exp.py --kind flow --H 16 --width 768 --evalonly flow_h16_big_s0 --noise 10 --tag flow_noise10_s0
python exp.py --kind flow --H 16 --width 768 --evalonly flow_h16_big_s0 --edge 1  --tag flow_edge_s0

# record simulator videos: kind H width checkpoint seeds [noise] [edge]
python record.py flow 16 768 flow_h16_big_s0 1000,1001,1002
```

`run_seed.sh <seed>` runs one small one-step model, the 16-step averaging model, the flow model and the robustness tests for one seed. The full-budget one-step model is the first `exp.py` line above. Each run appends a line to `results.jsonl`. A 60,000-step run takes roughly 20 to 45 minutes on two cores. `--budget <seconds>` stops and saves so a run can be resumed with the same command.

## What is in the model

- Input: the last two observations (8 block keypoints + pusher position each, 36 numbers).
- Network: a 4-hidden-layer MLP, about 1.8 million parameters at width 768.
- `--kind mse` regresses the next `H` actions. `--kind flow` learns a velocity field from noise to the action chunk (10 Euler steps at run time).
- `--ex` sets how many predicted actions are executed before re-planning (default `H/2`).

## Caveats

- 2D simulator, state input (no cameras), one task.
- Three seeds; flow matching ranged from 36% to 56% success across seeds.
- Training the averaging model longer made it worse (22% at 20k steps and width 512 in one run, 8% at 60k and width 768). Not diagnosed.
- In the result tables, the first seed's runs carry tags without a seed suffix (for example `flow_h16_big`).

## References

The code in this folder was written from scratch for the video. It builds on the following work.

Software and data
- Simulator: [gym-pusht](https://github.com/huggingface/gym-pusht) (Hugging Face)
- Demonstrations: [lerobot/pusht_keypoints](https://huggingface.co/datasets/lerobot/pusht_keypoints), 206 human episodes, from the [LeRobot](https://github.com/huggingface/lerobot) project
- [PyTorch](https://pytorch.org)

Papers
- Push-T task and diffusion for action generation: Chi et al., "Diffusion Policy: Visuomotor Policy Learning via Action Diffusion", 2023. [arXiv:2303.04137](https://arxiv.org/abs/2303.04137) · [code](https://github.com/real-stanford/diffusion_policy)
- Action chunking: Zhao et al., "Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware" (ACT / ALOHA), 2023. [arXiv:2304.13705](https://arxiv.org/abs/2304.13705) · [code](https://github.com/tonyzhaozh/act)
- Flow matching for robot actions (the training rule used in `--kind flow`): Black et al., "π0: A Vision-Language-Action Flow Model for General Robot Control", 2024. [arXiv:2410.24164](https://arxiv.org/abs/2410.24164) · [code](https://github.com/Physical-Intelligence/openpi)
- Robustness testing by perturbing the benchmark: Fei et al., "LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models", 2025. [arXiv:2510.13626](https://arxiv.org/abs/2510.13626) · [code](https://github.com/sylvestf/LIBERO-plus)
- Compounding errors in imitation learning: Ross, Gordon and Bagnell, "A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning" (DAgger), 2010. [arXiv:1011.0686](https://arxiv.org/abs/1011.0686)

Titles and authors were checked against the first page of each paper.

The models here are small simplified versions (a plain MLP), not the architectures from these papers.
