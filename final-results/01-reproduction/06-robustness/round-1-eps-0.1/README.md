# Round 1 · all 36 cells at ε = 0.1

[← Robustness phase](../README.md) · [Round 2 (paper settings) →](../round-2-eps-0.03/README.md) · [Full table (CSV)](results/table-12-17.csv) · [Verification log](results/verification.txt)

> [!NOTE]
> **This round used ε = 0.1, more than three times the paper's 0.03.** It was the predeclared assumption before the paper's Table 8 could be checked. It is kept as a documented earlier round. [Round 2](../round-2-eps-0.03/README.md) repeats every cell with the paper's settings and is the one to compare with the paper.

## In one paragraph

All 36 cells were measured on 19 December 2026, 32 of them on a Colab T4 and 4 (AP full-input) on Kaggle earlier. Under an attack three times larger than the paper's, the original models lose far more accuracy than the paper reports when all inputs may move (Initial full-input, −14 to −39 points). When only the 10 DIFS features may move, the Initial scores land within 4.4 points of the paper. Hardened models score 99.9–100% when attacked the way the paper does it, by replaying attacks made on the original model (transfer). Attacked directly (white-box), they score much lower.

## Results

🟢 within 2 points of the paper · 🟡 within 5 · 🔴 more than 5 · ⚪ not measured. **Our robust** is white-box for Initial cells and transfer for Retrained cells, the paper's protocol. The last column is the white-box score of the hardened model.

<details open>
<summary><b>Tables 12–17 · 36 cells</b></summary>

| Table | Scenario | Attack | Features | Model | Paper clean | Our clean | Paper robust | **Our robust** | Δ robust (pp) | White-box robust |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 12 | UAV | BIM | all inputs | Initial | 96.31 | 96.28 | 95.45 | **67.23** | 🔴 -28.22 | same |
| 12 | UAV | FGSM | all inputs | Initial | 96.34 | 96.28 | 95.50 | **81.88** | 🔴 -13.62 | same |
| 12 | UAV | BIM | all inputs | Retrained | 95.24 | 95.78 | 99.93 | **100.00** | 🟢 +0.07 | 44.25 |
| 12 | UAV | FGSM | all inputs | Retrained | 95.82 | 96.36 | 99.71 | **99.98** | 🟢 +0.27 | 46.35 |
| 13 | AP | FGSM | all inputs | Initial | 95.23 | 95.99 | 95.64 | **63.83** | 🔴 -31.81 | same |
| 13 | AP | BIM | all inputs | Initial | 96.17 | 95.99 | 94.51 | **55.71** | 🔴 -38.80 | same |
| 13 | AP | BIM | all inputs | Retrained | 95.44 | 96.07 | 99.91 | **99.96** | 🟢 +0.05 | 43.34 |
| 13 | AP | FGSM | all inputs | Retrained | 93.97 | 96.10 | 99.63 | **99.95** | 🟢 +0.32 | 45.50 |
| 14 | GCS | FGSM | all inputs | Initial | 69.54 | 90.33 | 94.88 | **70.51** | 🔴 -24.37 | same |
| 14 | GCS | BIM | all inputs | Initial | 78.93 | 90.33 | 86.32 | **56.61** | 🔴 -29.71 | same |
| 14 | GCS | BIM | all inputs | Retrained | 93.65 | 74.90 | 99.97 | **** | ⚪  | 33.13 |
| 14 | GCS | FGSM | all inputs | Retrained | 91.78 | 69.27 | 99.96 | **** | ⚪  | 51.63 |
| 15 | UAV | FGSM | IG + FPC | Initial | 96.26 | 96.28 | 96.91 | **99.64** | 🟡 +2.73 | same |
| 15 | UAV | FGSM | IG + FPC | Retrained | 91.05 | 96.66 | 99.36 | **100.00** | 🟢 +0.64 | 96.91 |
| 15 | UAV | FGSM | LIME + FPC | Initial | 96.30 | 96.28 | 95.75 | **99.68** | 🟡 +3.93 | same |
| 15 | UAV | FGSM | LIME + FPC | Retrained | 95.80 | 96.71 | 99.91 | **100.00** | 🟢 +0.09 | 96.75 |
| 15 | UAV | BIM | IG + FPC | Initial | 96.49 | 96.28 | 96.49 | **99.63** | 🟡 +3.14 | same |
| 15 | UAV | BIM | IG + FPC | Retrained | 95.65 | 96.55 | 99.93 | **100.00** | 🟢 +0.07 | 96.49 |
| 15 | UAV | BIM | LIME + FPC | Initial | 96.49 | 96.28 | 95.32 | **99.67** | 🟡 +4.35 | same |
| 15 | UAV | BIM | LIME + FPC | Retrained | 96.19 | 96.68 | 99.99 | **100.00** | 🟢 +0.01 | 96.60 |
| 16 | AP | FGSM | IG + FPC | Initial | 95.27 | 95.99 | 98.75 | **97.83** | 🟢 -0.92 | same |
| 16 | AP | FGSM | IG + FPC | Retrained | 70.69 | 96.91 | 93.14 | **99.98** | 🔴 +6.84 | 95.08 |
| 16 | AP | FGSM | LIME + FPC | Initial | 95.95 | 95.99 | 96.47 | **97.29** | 🟢 +0.82 | same |
| 16 | AP | FGSM | LIME + FPC | Retrained | 96.66 | 96.54 | 99.83 | **99.97** | 🟢 +0.14 | 92.83 |
| 16 | AP | BIM | IG + FPC | Initial | 96.02 | 95.99 | 97.46 | **97.79** | 🟢 +0.33 | same |
| 16 | AP | BIM | IG + FPC | Retrained | 95.07 | 95.41 | 99.93 | **99.95** | 🟢 +0.02 | 94.50 |
| 16 | AP | BIM | LIME + FPC | Initial | 95.91 | 95.99 | 98.47 | **97.20** | 🟢 -1.27 | same |
| 16 | AP | BIM | LIME + FPC | Retrained | 95.08 | 95.72 | 99.66 | **99.91** | 🟢 +0.25 | 93.60 |
| 17 | GCS | FGSM | IG + FPC | Initial | 66.87 | 90.33 | 99.76 | **96.18** | 🟡 -3.58 | same |
| 17 | GCS | FGSM | IG + FPC | Retrained | 93.90 | 85.03 | 99.91 | **99.99** | 🟢 +0.08 | 95.43 |
| 17 | GCS | FGSM | LIME + FPC | Initial | 64.82 | 90.33 | 97.80 | **99.12** | 🟢 +1.32 | same |
| 17 | GCS | FGSM | LIME + FPC | Retrained | 73.54 | 86.01 | 99.44 | **99.94** | 🟢 +0.50 | 81.49 |
| 17 | GCS | BIM | IG + FPC | Initial | 79.26 | 90.33 | 95.57 | **96.09** | 🟢 +0.52 | same |
| 17 | GCS | BIM | IG + FPC | Retrained | 77.52 | 93.75 | 99.97 | **100.00** | 🟢 +0.03 | 70.23 |
| 17 | GCS | BIM | LIME + FPC | Initial | 77.11 | 90.33 | 96.46 | **99.03** | 🟡 +2.57 | same |
| 17 | GCS | BIM | LIME + FPC | Retrained | 82.29 | 86.66 | 99.97 | **99.93** | 🟢 -0.04 | 54.82 |

</details>

![Full-input attacks](figures/robust-full-input.png)

![DIFS-constrained attacks](figures/robust-difs.png)

<p align="center"><img src="figures/agreement.png" width="560" alt="Every cell against the paper"></p>

<details>
<summary><b>Retraining curves</b> · clean validation accuracy per epoch for every hardened model</summary>

![Retraining curves](figures/retraining-curves.png)

GCS full-input hardening is unstable at ε = 0.1: validation accuracy swings between 40% and 80% from epoch to epoch. UAV and AP stay near 96%.

</details>

## What the numbers say

| Group | Cells | Δ against the paper (points) | Reading |
|---|---:|---|---|
| Full-input · Initial | 6 | −38.8 to −13.6 | The attack is 3.3× larger than the paper's, so far more rows flip. Round 2 tests this directly. |
| Full-input · Retrained (transfer) | 4 of 6 | +0.05 to +0.32 | Matches the paper. GCS transfer wasn't measured in this round. |
| DIFS · Initial | 12 | −3.6 to +4.4 | Close to the paper even at the larger ε, because only 10 features move and the class band clips most of the extra budget. |
| DIFS · Retrained (transfer) | 12 | −0.04 to +6.84 | Matches the paper, except AP IG+FPC FGSM, where the paper's own value (93.14%) is low. |

## Other things this round showed

- **White-box scores on hardened models are much lower.** Full-input: 33–52%. DIFS: 55–97%. The paper doesn't report this harder test.
- **GCS clean accuracy differs from the paper's rows.** The GCS model is 90.33% accurate on clean data. The paper prints 64.82–79.26% for the same model across Tables 14 and 17. Full-input hardening at ε = 0.1 also cost GCS clean accuracy (74.9% after BIM, 69.3% after FGSM).
- **Retraining varies from run to run.** Repeating the UAV full-input retraining on CPU gave white-box scores of 43.1% (FGSM) and 28.2% (BIM), against Colab's 46.3% and 44.3%. AP IG+FPC FGSM gave 92.65% against 95.08%. The Initial cells, which involve no training, agreed to within 0.08 points.

## Where each number comes from

| Cells | Run | Folder |
|---|---|---|
| 32 cells (UAV and GCS full-input, all 24 DIFS) | Colab T4, 19 Dec | [results/cells](results/cells) |
| AP full-input Initial ×2 | CPU rerun with the verified true-label policy, 19 Dec. The earlier pilots gave 63.61% and 55.64%. | [results/cells/AP/full-input](results/cells/AP/full-input) |
| AP full-input Retrained ×2, white-box | Kaggle T4 hardening, earlier | [ap-gpu-evidence](../../independent/robustness/ap-gpu-evidence.json) · [ap-bim-gpu-evidence](../../independent/robustness/ap-bim-gpu-evidence.json) |
| AP full-input Retrained ×2, transfer | CPU, using the same two Kaggle checkpoints (hashes `210a004f…`, `1d482506…`) | [results/transfer/AP](results/transfer/AP) |
| UAV full-input Retrained ×2, transfer | CPU replicate checkpoints | [results/cpu-replicates/uav-full-input-transfer.json](results/cpu-replicates/uav-full-input-transfer.json) |
| Cross-checks | CPU replicates of UAV full-input (4 cells) and AP IG+FPC FGSM (2 cells) | [results/cpu-replicates](results/cpu-replicates) |

Settings for every cell: ε = 0.1, BIM α = 0.01 × 10 steps, true labels, retraining up to 20 epochs with patience 5, seed 42. [Code used in this round](../code/round-1/).
