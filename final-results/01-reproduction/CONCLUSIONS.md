# Part A · Conclusions

[← Part A](README.md) · [📄 Part A report (PDF)](Part-A-Report.pdf) · [Robustness phase](06-robustness/README.md) · [Tables 18–19](06-robustness/tables-18-19/README.md) · [Paper](https://doi.org/10.3390/drones10070503)

![Part A](https://img.shields.io/badge/Part%20A-complete%20(1%20seed)-1a9e77) ![cells](https://img.shields.io/badge/robustness%20cells-36%20%2F%2036%20at%20%CE%B5%3D0.03-1a9e77) ![seeds](https://img.shields.io/badge/seeds-1%20of%203-f0a500)

This page sums up what the independent reproduction of Alsaraireh, Al-Fayoumi and Alnabhan (*Drones* 2026, 10, 503) found, phase by phase. Every number links back to its evidence. Differences are ours minus the paper's, in percentage points.

## The answer in four lines

1. **Clean detection reproduces for UAV and Access Point** (accuracy within 0.3 points). GCS is unstable between runs.
2. **Attacks on the original models reproduce at the paper's settings** (ε = 0.03): full-input cells within −2.9 to +5.0 points, DIFS cells within −1.1 to +4.6.
3. **The paper's 99%+ robustness after retraining reproduces when scored the paper's way** (transfer, §4.5): 99.76–100% in all 18 Retrained cells.
4. **Two things don't reproduce or go beyond the paper:** hardened models stay vulnerable to attacks built against them directly (white-box, 43.79–97.94%), and retraining GCS can cost a lot of clean accuracy (down to 56.44%).

## Phase by phase

| Phase | Paper | Result | Agreement | Evidence |
|---|---|---|:---:|---|
| 1 · Data and preprocessing | §4.2, Tables 5–7 | All three datasets rebuilt from public sources. Two data problems documented: duplicated UAV DoS records and shifted GCS column names. | 🟢 | [preprocessing report](../../reports/preprocessing_report.md) · [independent report §2](independent/README.md) |
| 2 · Clean CNNs | Tables 9–11 | UAV 96.28% / 85.97% macro F1, AP 95.99% / 94.63%, GCS 90.33% / 67.36% (best run; three-seed mean 78.55%). | 🟢 UAV, AP · 🟡 GCS | [UAV](02-uav/README.md) · [AP](01-access-point/README.md) · [GCS](03-gcs/README.md) |
| 3 · DIFS rankings | Figures 9–11 | IG + FPC and LIME + FPC top tens for all three scenarios. The two agree on 9 (AP), 8 (UAV) and 3 (GCS) of ten features. | 🟢 | [Figures 9–11](independent/README.md#3-independent-feature-selection--figures-911) |
| 4 · Attacks, original model | Tables 12–17 (Initial) | 18 cells at ε = 0.03: 17 within 5 points, 9 within 2. Only GCS full-input BIM is more than 5 points away (+5.04). | 🟢🟡 | [Round 2](06-robustness/round-2-eps-0.03/README.md) |
| 5 · Retraining | Tables 12–17 (Retrained) | 18 cells, 99.76–100% by transfer. White-box scores are lower (supplementary). GCS clean accuracy after retraining 56.44–95.37%. | 🟢 robustness · 🔴 GCS clean | [Round 2](06-robustness/round-2-eps-0.03/README.md) |
| 6 · Summary tables | Tables 18–19 | Robustness and ASR agree with every mark. Clean accuracy agrees for UAV and AP and for both GCS × marks; it disagrees for GCS FGSM IG + FPC. No 4–8× speed-up observed. | 🟡 | [Tables 18–19](06-robustness/tables-18-19/README.md) |

🟢 agrees · 🟡 partly agrees · 🔴 doesn't agree

## What we are confident about

- **The pipeline matches the paper's description** wherever the paper is specific: architecture, Table 8 training settings, attack definitions (§2.3), DIFS clipping (Eqs. 9–11) and the retraining-and-rescoring protocol (§4.5). → [Paper settings](06-robustness/method/PAPER-SETTINGS.md)
- **Every robustness number is checked.** Every round 2 cell and every Colab cell of round 1 records its input hashes, settings and per-row correctness flags, and a separate script recounts the score. → [Protocol](06-robustness/method/PROTOCOL.md)
- **ε explains the earlier gap.** At ε = 0.1 the full-input cells were 14–39 points below the paper; at ε = 0.03 they're within 5. → [Round 1](06-robustness/round-1-eps-0.1/README.md)

## What needs care when reading the paper

- **"Robust after retraining" depends on the test.** The paper re-scores hardened models on adversarial examples made for the original model. Attacks built against the hardened model succeed far more often. A deployed system would face the second kind.
- **GCS results are fragile.** Two runs with the same seed differed by 26.74 accuracy points, retraining moves clean accuracy by up to 34 points, and the two feature rankings share only 3 of ten features.
- **The efficiency claim isn't testable with the described pipeline.** Our CNN reads every input in both settings, so DIFS changes only which features the attack moves, and retraining time per epoch is about the same.
- **Shorter feature lists don't prove interpretability.** Ten ranked features against 44–84 inputs is a fact; whether that makes decisions easier to understand needs a user study.

## Assumptions we made

| Assumption | Why | Where |
|---|---|---|
| BIM uses T = 10 steps | The paper gives α = ε/T but not T | [Paper settings](06-robustness/method/PAPER-SETTINGS.md) |
| DIFS clipping uses the true class's training mean ± 1 std | Eq. 11 says "within the attack class c's cluster" | same |
| Retraining keeps the original validation split | §4.5 re-splits the combined data 70/15/15; we kept frozen splits so every cell uses the same test rows | same |
| Clean checkpoints were chosen after seeing test scores | Several rounds were needed to match the paper's splits | [independent report §2](independent/README.md) |
| One seed (42) | The paper averages three; seeds 43 and 44 are prepared | [Round 2](06-robustness/round-2-eps-0.03/README.md) |

## What we don't claim

- That DIFS-perturbed traffic would still work as real network traffic.
- That hardening protects against an attacker who adapts to the hardened model.
- A matched efficiency or interpretability comparison.

## What's left

- **Seeds 43 and 44** for the paper's three-seed mean ± std. A Colab notebook runs them in about two hours of T4 time: [`uav-ids-robustness-v3.ipynb`](06-robustness/code/round-2/uav-ids-robustness-v3.ipynb).
- Parts B (other classifiers) and C (other feature selectors) are starting. See the [team handoff](../../docs/HANDOFF.md).
