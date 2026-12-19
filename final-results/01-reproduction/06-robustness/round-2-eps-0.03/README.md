# Round 2 · all 36 cells with the paper's settings (ε = 0.03)

[← Robustness phase](../README.md) · [← Round 1](../round-1-eps-0.1/README.md) · [Paper settings](../method/PAPER-SETTINGS.md) · [Tables 18–19](../tables-18-19/README.md) · [Full table (CSV)](results/table-12-17.csv) · [Verification log](results/verification.txt)

![cells](https://img.shields.io/badge/cells-36%20%2F%2036-1a9e77) ![verified](https://img.shields.io/badge/verification-42%20%2F%2042%20passed-1a9e77) ![eps](https://img.shields.io/badge/%CE%B5-0.03%20(Table%208)-3b6fd8) ![seed](https://img.shields.io/badge/seeds-1%20of%203-f0a500)

> [!TIP]
> **This is the round to compare with the paper.** It uses the paper's Table 8 settings: ε = 0.03, BIM α = 0.003 over 10 steps, retraining up to 10 epochs. Retrained models are scored by transfer, the paper's §4.5 protocol.

## In one paragraph

With the paper's attack size, our results come close to the paper's almost everywhere. Before retraining, full-input cells land 2.9 points below to 5.0 points above the paper, and 4 of 6 are within 2 points. DIFS cells land 1.1 points below to 4.6 above. After retraining, every cell scores 99.76–100% by transfer, matching the paper's 99%+. Two things don't match. GCS loses a lot of clean accuracy when it's retrained (down to 56.44%), and every hardened model is much easier to fool when the attack is built against it directly (white-box, 43.79–97.94%), a test the paper doesn't report.

## Results

🟢 within 2 points of the paper · 🟡 within 5 · 🔴 more than 5. **Our robust** is white-box for Initial cells and transfer for Retrained cells, the paper's protocol. The last column is the white-box score of the hardened model.

<details open>
<summary><b>Tables 12–17 · 36 cells</b></summary>

| Table | Scenario | Attack | Features | Model | Paper clean | Our clean | Paper robust | **Our robust** | Δ robust (pp) | White-box robust |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 12 | UAV | BIM | all inputs | Initial | 96.31 | 96.28 | 95.45 | **94.69** | 🟢 -0.76 | same |
| 12 | UAV | FGSM | all inputs | Initial | 96.34 | 96.28 | 95.50 | **94.75** | 🟢 -0.75 | same |
| 12 | UAV | BIM | all inputs | Retrained | 95.24 | 96.39 | 99.93 | **99.99** | 🟢 +0.06 | 76.42 |
| 12 | UAV | FGSM | all inputs | Retrained | 95.82 | 96.59 | 99.71 | **99.99** | 🟢 +0.28 | 83.37 |
| 13 | AP | FGSM | all inputs | Initial | 95.23 | 95.99 | 95.64 | **94.54** | 🟢 -1.10 | same |
| 13 | AP | BIM | all inputs | Initial | 96.17 | 95.99 | 94.51 | **94.32** | 🟢 -0.19 | same |
| 13 | AP | BIM | all inputs | Retrained | 95.44 | 97.17 | 99.91 | **99.97** | 🟢 +0.06 | 86.24 |
| 13 | AP | FGSM | all inputs | Retrained | 93.97 | 96.91 | 99.63 | **99.98** | 🟢 +0.35 | 88.43 |
| 14 | GCS | FGSM | all inputs | Initial | 69.54 | 90.33 | 94.88 | **91.95** | 🟡 -2.93 | same |
| 14 | GCS | BIM | all inputs | Initial | 78.93 | 90.33 | 86.32 | **91.36** | 🔴 +5.04 | same |
| 14 | GCS | BIM | all inputs | Retrained | 93.65 | 56.97 | 99.97 | **100.00** | 🟢 +0.03 | 59.84 |
| 14 | GCS | FGSM | all inputs | Retrained | 91.78 | 80.51 | 99.96 | **100.00** | 🟢 +0.04 | 43.79 |
| 15 | UAV | FGSM | IG + FPC | Initial | 96.26 | 96.28 | 96.91 | **99.88** | 🟡 +2.97 | same |
| 15 | UAV | FGSM | IG + FPC | Retrained | 91.05 | 96.53 | 99.36 | **100.00** | 🟢 +0.64 | 97.83 |
| 15 | UAV | FGSM | LIME + FPC | Initial | 96.30 | 96.28 | 95.75 | **99.89** | 🟡 +4.14 | same |
| 15 | UAV | FGSM | LIME + FPC | Retrained | 95.80 | 96.70 | 99.91 | **100.00** | 🟢 +0.09 | 97.74 |
| 15 | UAV | BIM | IG + FPC | Initial | 96.49 | 96.28 | 96.49 | **99.88** | 🟡 +3.39 | same |
| 15 | UAV | BIM | IG + FPC | Retrained | 95.65 | 96.54 | 99.93 | **100.00** | 🟢 +0.07 | 97.94 |
| 15 | UAV | BIM | LIME + FPC | Initial | 96.49 | 96.28 | 95.32 | **99.89** | 🟡 +4.57 | same |
| 15 | UAV | BIM | LIME + FPC | Retrained | 96.19 | 96.39 | 99.99 | **100.00** | 🟢 +0.01 | 97.91 |
| 16 | AP | FGSM | IG + FPC | Initial | 95.27 | 95.99 | 98.75 | **99.41** | 🟢 +0.66 | same |
| 16 | AP | FGSM | IG + FPC | Retrained | 70.69 | 95.98 | 93.14 | **100.00** | 🔴 +6.86 | 95.20 |
| 16 | AP | FGSM | LIME + FPC | Initial | 95.95 | 95.99 | 96.47 | **99.14** | 🟡 +2.67 | same |
| 16 | AP | FGSM | LIME + FPC | Retrained | 96.66 | 94.04 | 99.83 | **99.96** | 🟢 +0.13 | 97.40 |
| 16 | AP | BIM | IG + FPC | Initial | 96.02 | 95.99 | 97.46 | **99.41** | 🟢 +1.95 | same |
| 16 | AP | BIM | IG + FPC | Retrained | 95.07 | 96.57 | 99.93 | **100.00** | 🟢 +0.07 | 97.22 |
| 16 | AP | BIM | LIME + FPC | Initial | 95.91 | 95.99 | 98.47 | **99.13** | 🟢 +0.66 | same |
| 16 | AP | BIM | LIME + FPC | Retrained | 95.08 | 96.90 | 99.66 | **99.99** | 🟢 +0.33 | 96.28 |
| 17 | GCS | FGSM | IG + FPC | Initial | 66.87 | 90.33 | 99.76 | **98.67** | 🟢 -1.09 | same |
| 17 | GCS | FGSM | IG + FPC | Retrained | 93.90 | 82.25 | 99.91 | **99.94** | 🟢 +0.03 | 95.35 |
| 17 | GCS | FGSM | LIME + FPC | Initial | 64.82 | 90.33 | 97.80 | **99.40** | 🟢 +1.60 | same |
| 17 | GCS | FGSM | LIME + FPC | Retrained | 73.54 | 95.37 | 99.44 | **99.76** | 🟢 +0.32 | 62.43 |
| 17 | GCS | BIM | IG + FPC | Initial | 79.26 | 90.33 | 95.57 | **98.65** | 🟡 +3.08 | same |
| 17 | GCS | BIM | IG + FPC | Retrained | 77.52 | 56.44 | 99.97 | **100.00** | 🟢 +0.03 | 83.25 |
| 17 | GCS | BIM | LIME + FPC | Initial | 77.11 | 90.33 | 96.46 | **99.39** | 🟡 +2.93 | same |
| 17 | GCS | BIM | LIME + FPC | Retrained | 82.29 | 67.93 | 99.97 | **100.00** | 🟢 +0.03 | 95.14 |

</details>

![Full-input attacks](figures/robust-full-input.png)

![DIFS-constrained attacks](figures/robust-difs.png)

<p align="center"><img src="figures/agreement.png" width="560" alt="Every cell against the paper"></p>

![Clean accuracy in each cell](figures/clean.png)

<details>
<summary><b>Retraining curves</b> · clean validation accuracy per epoch for every hardened model</summary>

![Retraining curves](figures/retraining-curves.png)

UAV and AP stay near 96% throughout. GCS swings between about 40% and 95% from one epoch to the next, so the checkpoint picked by validation loss can land on a poor epoch. That explains the GCS clean-accuracy drops in the table.

</details>

## What the numbers say

| Group | Cells | Δ against the paper (points) | Reading |
|---|---:|---|---|
| Full-input · Initial | 6 | −2.93 to +5.04 | Close to the paper. UAV and AP are within 1.1 points. GCS BIM is the only red cell, and the paper's own GCS rows are uneven (its BIM score is 8.6 points below its FGSM score). |
| Full-input · Retrained (transfer) | 6 | +0.03 to +0.35 | Matches the paper. |
| DIFS · Initial | 12 | −1.09 to +4.57 | Close. Our DIFS attacks are slightly weaker than the paper's for UAV (+3.0 to +4.6), so a few more rows survive. |
| DIFS · Retrained (transfer) | 12 | +0.01 to +6.86 | Matches the paper, except AP IG + FPC FGSM, where the paper's own value (93.14%) is low. |

## Compared with round 1 (ε = 0.1)

| Group | Round 1 Δ (points) | Round 2 Δ (points) |
|---|---|---|
| Full-input · Initial | −38.8 to −13.6 | **−2.9 to +5.0** |
| DIFS · Initial | −3.6 to +4.4 | −1.1 to +4.6 |
| Retrained (transfer) | −0.04 to +6.84 | +0.01 to +6.86 |

Using the paper's ε closes the full-input gap almost completely. That confirms the round 1 gap came from the larger attack, not from a difference in the models.

## Other things this round showed

- **White-box scores on hardened models are much lower than transfer scores.** Full-input: 43.79–88.43%. DIFS: 62.43–97.94%. The paper doesn't report this harder test, so it is supplementary.
- **GCS clean accuracy collapses after some retraining runs.** It falls from 90.33% to 56.97% (full-input BIM), 56.44% (DIFS IG BIM) and 67.93% (DIFS LIME BIM), while DIFS LIME FGSM rose to 95.37%. UAV and AP change by less than 2 points in every cell.
- **The paper's GCS clean numbers vary across rows for the same original model** (64.82–79.26% Initial), while ours is 90.33% in every Initial row, so GCS clean columns are hard to compare.
- **One seed only.** The paper reports the mean of three seeds. Round 1 showed retrained white-box scores can move by up to 16 points between runs, so retrained numbers here are approximate.

## How it ran

- **On CPU, in this workspace:** [`run-cells.py`](../code/round-2/run-cells.py) ran all 36 cells for seed 42 between 15:41 and 23:47 UTC on 19 December 2026 (486 minutes).
- **Verified:** [`verify_cells.py`](../code/verify_cells.py) passed all 42 entries (36 cells plus 6 full-input transfer scores): input hashes, clean-correct counts, ε = 0.03, α = 0.003, 10 steps, and recounted scores. Our DIFS attack matched ART on unconstrained inputs in every scenario.
- **Extra seeds (optional):** [`uav-ids-robustness-v3.ipynb`](../code/round-2/uav-ids-robustness-v3.ipynb) runs the same cells on a Colab T4, and its last section adds seeds 43 and 44. It needs the private input payload `pay3.tgz`, which is not published.

Settings for every cell: ε = 0.03, BIM α = 0.003 × 10 steps, true labels, retraining up to 10 epochs with patience 5, seed 42. Each cell folder holds `summary.json`, `settings.json`, `paired.csv.gz` and, for retrained cells, `training/history.csv`.
