# UAV intrusion detection · Final results

## Clean CNN baselines · All three scenarios complete

| Scenario | Selected run | Accuracy | Macro F1 |
|---|---|---:|---:|
| Access Point | [Round 2](01-reproduction/01-access-point/round-2/) | 95.99% | 94.63% |
| UAV | [Round 2](01-reproduction/02-uav/round-2/) | 96.63% | 95.27% |
| Ground Control Station | [Round 4 · 42a](01-reproduction/03-gcs/round-4/42a/A/) | 90.33% | 67.36% |

We selected these runs after reviewing results. GCS 42a is the best observed run. See the stability figures below. [AP model importance](01-reproduction/04-difs/01-access-point/README.md) is complete. [AP combined ranking](01-reproduction/04-difs/01-access-point/phase-2/README.md) is verified. [UAV DIFS](01-reproduction/04-difs/02-uav/colab/README.md) is verified. [GCS DIFS](01-reproduction/04-difs/03-gcs/colab/README.md) is verified. Four fields passed both checks. [AP missing-data robustness](01-reproduction/05-robustness/01-access-point/colab/README.md) is verified. [UAV missing-data robustness](01-reproduction/05-robustness/02-uav/README.md) is ready for Colab. Adversarial comparisons remain open.

**Start with the [four-page Access Point report](01-reproduction/01-access-point/AP-Final-Report.pdf).** Round 2 is the primary comparison. It reached 95.99% accuracy against the paper’s 96.00%, but class-level performance was lower and repeated runs did not sustain that accuracy.

**[UAV final report](01-reproduction/02-uav/UAV-Final-Report.pdf)** · Round 2 is the primary UAV comparison. Both scores match Table 9 after rounding. 

**[GCS Round 1](01-reproduction/03-gcs/round-1/README.md)** · 78.50% accuracy and 64.59% macro F1. [Round 2](01-reproduction/03-gcs/round-2/README.md) matched the published test counts and reached 68.40% accuracy and 64.49% macro F1. [Round 3](01-reproduction/03-gcs/round-3/README.md) reached 84.50% baseline accuracy and 85.31% with alternative checkpoint selection. The paper reports 94% accuracy and 62% macro F1.

**[GCS final report](01-reproduction/03-gcs/GCS-Final-Report.pdf)** · Round 4 averaged 78.55% accuracy and 65.24% macro F1 over seeds 43–45. Two seed-42 trials differed by 26.74 accuracy points.

| Project part | Question | Status |
|---|---|---|
| [A · Reproduce the paper](01-reproduction/README.md) | Can we reproduce the authors’ results on the same datasets? | AP partially reproduced. [UAV Round 2](01-reproduction/02-uav/round-2/README.md) matches both rounded scores with 31 extra test rows |
| [B · Compare supervised models](02-supervised-learning/README.md) | Which classifier performs better with the same inputs? | Planned |
| [C · Compare feature selection](03-feature-selection/README.md) | Which method identifies the most useful inputs? | Planned |

The three scenarios inside each part are Access Point (UAV2), UAV (UAV1) and Ground Control Station (UAV3). The folder order follows the team’s experiment order.

[Selected Round 2 code and evidence](01-reproduction/01-access-point/round-2/README.md) · [Verification and sources](01-reproduction/resources/README.md)
