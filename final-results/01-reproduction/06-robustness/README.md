# Phase 6 · Adversarial robustness (Tables 12–19)

[← Part A](../README.md) · [Paper settings](method/PAPER-SETTINGS.md) · [Protocol](method/PROTOCOL.md) · [Timeline](method/TIMELINE.md) · [Round 1](round-1-eps-0.1/README.md) · [Round 2](round-2-eps-0.03/README.md)

![cells](https://img.shields.io/badge/cells%20measured-36%20%2F%2036-1a9e77) ![round 1](https://img.shields.io/badge/round%201-%CE%B5%20%3D%200.1%20%C2%B7%20done-3b6fd8) ![round 2](https://img.shields.io/badge/round%202-%CE%B5%20%3D%200.03%20%C2%B7%20done-1a9e77) ![verified](https://img.shields.io/badge/verification-74%20%2F%2074%20passed-1a9e77)

This phase reproduces the paper's robustness experiments: how well each intrusion-detection CNN keeps its answers when an attacker nudges its inputs, before and after adversarial retraining.

```mermaid
flowchart LR
    subgraph P1["Tables 12–14 · full-input"]
      a1["FGSM / BIM on<br/>all features"] --> a2["Initial"] --> a3["Retrained"]
    end
    subgraph P2["Tables 15–17 · DIFS"]
      b1["FGSM / BIM on the<br/>top-10 DIFS features,<br/>clipped to class mean ± 1 std"] --> b2["Initial"] --> b3["Retrained"]
    end
    subgraph P3["Tables 18–19 · discussion"]
      c1["Selected configurations<br/>and trade-offs"]
    end
    P1 --> P3
    P2 --> P3
```

## The 36 cells

Each scenario has 12 cells: 2 attacks × 2 model states for all inputs, plus 2 attacks × 2 states × 2 feature-ranking methods (IG + FPC, LIME + FPC) for DIFS.

| Scenario | Paper's name | Full-input (Tables 12–14) | DIFS (Tables 15–17) | Round 1 | Round 2 |
|---|---|---|---|---|---|
| **UAV** | UAV1-IDS | Table 12 · 4 cells | Table 15 · 8 cells | ✅ 12 / 12 | ✅ 12 / 12 |
| **Access Point** | UAV2-IDS | Table 13 · 4 cells | Table 16 · 8 cells | ✅ 12 / 12 | ✅ 12 / 12 |
| **Ground Control Station** | UAV3-IDS | Table 14 · 4 cells | Table 17 · 8 cells | ✅ 12 / 12 | ✅ 12 / 12 |

## Rounds

| Round | Settings | Status | Read |
|---|---|---|---|
| [**1**](round-1-eps-0.1/README.md) | ε = 0.1, α = 0.01, retraining ≤ 20 epochs | ✅ 36 / 36, verified. Kept as a documented earlier round. | [results](round-1-eps-0.1/README.md) |
| [**2**](round-2-eps-0.03/README.md) | **ε = 0.03, α = 0.003, retraining ≤ 10 epochs** (the paper's Table 8) | ✅ 36 / 36, verified. **Compare this round with the paper.** | [results](round-2-eps-0.03/README.md) |

## What we found

1. **With the paper's settings, our results land close to the paper's.** Before retraining, full-input cells are within −2.9 to +5.0 points and DIFS cells within −1.1 to +4.6. → [Round 2](round-2-eps-0.03/README.md)
2. **Retrained models match the paper's 99%+ when scored the paper's way.** Transfer scores are 99.76–100% in all 18 Retrained cells.
3. **The round 1 gap came from the attack size.** At ε = 0.1, full-input cells were 14–39 points below the paper. At ε = 0.03 the gap is gone. → [Round 1](round-1-eps-0.1/README.md)
4. **Hardened models are much weaker against white-box attacks** (43.79–97.94%) than the transfer scores suggest. The paper doesn't report this test, so it's shown here as supplementary.
5. **GCS retraining is unstable.** Clean accuracy after retraining ranges from 56.44% to 95.37%, against 90.33% before. UAV and AP move by less than 2 points.
6. **Tables 18 and 19 partly agree.** Robustness and attack success match the paper's marks; clean accuracy matches for UAV and AP; the claimed 4–8× speed-up isn't observed. → [Tables 18–19](tables-18-19/README.md)

## Folder guide

| Folder | What's inside |
|---|---|
| [method/](method/) | What the paper specifies, how each cell is measured, and how the day unfolded |
| [round-1-eps-0.1/](round-1-eps-0.1/) | Results, figures and per-cell evidence for ε = 0.1 |
| [round-2-eps-0.03/](round-2-eps-0.03/) | The same for the paper's settings |
| [tables-18-19/](tables-18-19/) | Tables 18 and 19, rebuilt from measured results (round 2, with round 1 kept) |
| [code/](code/) | Runners, notebooks, verification and report scripts for each round |

Each cell folder holds `summary.json` (scores), `settings.json` (every setting and input hash), `history.csv` (training curve, Retrained only) and `paired.csv.gz` (per-row correctness). Checkpoints and input tensors stay private.
