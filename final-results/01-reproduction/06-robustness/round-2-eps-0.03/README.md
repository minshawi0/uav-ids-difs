# Round 2 · all 36 cells with the paper's settings (ε = 0.03)

[← Robustness phase](../README.md) · [← Round 1](../round-1-eps-0.1/README.md) · [Paper settings](../method/PAPER-SETTINGS.md)

> [!IMPORTANT]
> **In progress.** This round started on 19 December 2026 at 15:41 UTC. Results appear here once every cell has passed [verification](../code/verify_cells.py).

## What changes from round 1

| Setting | Round 1 | Round 2 | Source |
|---|---|---|---|
| ε | 0.1 | **0.03** | Table 8 |
| BIM step α | 0.01 | **0.003** (ε / T, T = 10) | §2.3 |
| Retraining epochs | up to 20 | **up to 10** | Table 8, §4.5 |
| Primary Retrained score | white-box | **transfer** | §4.5 |
| Seeds | 42 | 42, with 43 and 44 optional | §5.3 |

Everything else (models, test cohorts, DIFS lists, class band, hardening recipe, checks) is unchanged.

## How it runs

- **On CPU:** [`run-cells.py`](../code/round-2/run-cells.py) runs all 36 cells for one seed, resuming where it stopped.
- **On Colab:** [`uav-ids-robustness-v3.ipynb`](../code/round-2/uav-ids-robustness-v3.ipynb) runs the same cells on a T4 GPU, about an hour per seed. It needs the private input payload `pay3.tgz` (the three bundles and DIFS lists), which is not published here.
