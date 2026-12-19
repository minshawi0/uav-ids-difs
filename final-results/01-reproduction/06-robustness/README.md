# Phase 6 · Adversarial robustness (Tables 12–19)

[← Part A](../README.md) · [Paper settings](method/PAPER-SETTINGS.md) · [Protocol](method/PROTOCOL.md) · [Timeline](method/TIMELINE.md) · [Round 1](round-1-eps-0.1/README.md) · [Round 2](round-2-eps-0.03/README.md)

![cells](https://img.shields.io/badge/cells%20measured-36%20%2F%2036-1a9e77) ![round 1](https://img.shields.io/badge/round%201-%CE%B5%20%3D%200.1%20%C2%B7%20done-3b6fd8) ![round 2](https://img.shields.io/badge/round%202-%CE%B5%20%3D%200.03%20%C2%B7%20running-f0a500) ![verified](https://img.shields.io/badge/verification-32%20%2F%2032%20passed-1a9e77)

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
| **UAV** | UAV1-IDS | Table 12 · 4 cells | Table 15 · 8 cells | ✅ 12 / 12 | ⏳ running |
| **Access Point** | UAV2-IDS | Table 13 · 4 cells | Table 16 · 8 cells | ✅ 12 / 12 | ⏳ running |
| **Ground Control Station** | UAV3-IDS | Table 14 · 4 cells | Table 17 · 8 cells | ✅ 12 / 12 | ⏳ running |

## Rounds

| Round | Settings | Status | Read |
|---|---|---|---|
| [**1**](round-1-eps-0.1/README.md) | ε = 0.1, α = 0.01, retraining ≤ 20 epochs | ✅ 36 / 36, verified. Kept as a documented earlier round. | [results](round-1-eps-0.1/README.md) |
| [**2**](round-2-eps-0.03/README.md) | **ε = 0.03, α = 0.003, retraining ≤ 10 epochs** (the paper's Table 8) | ⏳ running | [plan](round-2-eps-0.03/README.md) |

## What we know so far

1. **The paper's settings were confirmed on 19 December.** Table 8 gives ε = 0.03, and §4.5 scores retrained models on attacks made for the original model. Round 1 had used ε = 0.1. → [Paper settings](method/PAPER-SETTINGS.md)
2. **Retrained models match the paper when scored the paper's way.** In round 1, transfer scores were 99.9–100% in every measured Retrained cell, against the paper's 93.1–99.99%.
3. **DIFS Initial cells match the paper even at the larger ε.** All 12 were within 4.4 points.
4. **Full-input Initial cells were far below the paper at ε = 0.1.** Round 2 checks whether the paper's smaller ε closes the gap.
5. **Hardened models are much weaker against white-box attacks** than the transfer scores suggest. The paper doesn't report this test, so it's shown here as supplementary.

## Folder guide

| Folder | What's inside |
|---|---|
| [method/](method/) | What the paper specifies, how each cell is measured, and how the day unfolded |
| [round-1-eps-0.1/](round-1-eps-0.1/) | Results, figures and per-cell evidence for ε = 0.1 |
| [round-2-eps-0.03/](round-2-eps-0.03/) | The same for the paper's settings |
| [tables-18-19/](tables-18-19/) | Tables 18 and 19, rebuilt from measured results (round 1 now, round 2 when verified) |
| [code/](code/) | Runners, notebooks, verification and report scripts for each round |

Each cell folder holds `summary.json` (scores), `settings.json` (every setting and input hash), `history.csv` (training curve, Retrained only) and `paired.csv.gz` (per-row correctness). Checkpoints and input tensors stay private.
