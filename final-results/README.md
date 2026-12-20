# UAV intrusion detection · Final results

**[Current independent comparison and paired Figures 9–11](01-reproduction/independent/README.md)** · The earlier audit and roadmap are historical. Original results below are retained for provenance.

[Reproduction audit](../docs/archive/REPRODUCTION-AUDIT.md) · [Roadmap](../docs/archive/REPRODUCTION-ROADMAP.md)

## Clean CNN comparisons · Partial reproduction

| Scenario | Selected run | Accuracy | Macro F1 |
|---|---|---:|---:|
| Access Point | [Round 2](01-reproduction/01-access-point/round-2/) | 95.99% | 94.63% |
| UAV | [Round 2](01-reproduction/02-uav/round-2/) | 96.28% | 85.97% |
| Ground Control Station | [Round 4 · 42a](01-reproduction/03-gcs/round-4/42a/A/) | 90.33% | 67.36% |

We chose these comparisons after reviewing test scores. GCS 42a is the best observed run. The [original DIFS files](01-reproduction/04-difs/) document the IG branch. The independent comparison adds paired LIME rankings. Tables 12–19 are reproduced in [Phase 6](01-reproduction/06-robustness/README.md); see the [Part A conclusions](01-reproduction/CONCLUSIONS.md). Supplementary experiments are excluded.

**Start with the [four-page Access Point report](01-reproduction/01-access-point/AP-Final-Report.pdf).** Round 2 is the primary comparison. It reached 95.99% accuracy against the paper’s 96.00%, but class-level performance was lower and repeated runs did not sustain that accuracy.

**[UAV final report](01-reproduction/02-uav/UAV-Final-Report.pdf)** · Round 2 is the primary UAV comparison. Round 1 scored 96.63% accuracy and 95.27% macro F1. Round 2 agrees with Table 9 only at whole-percent precision and differs on 12 of 13 class counts. 

**[GCS Round 1](01-reproduction/03-gcs/round-1/README.md)** · 78.50% accuracy and 64.59% macro F1. [Round 2](01-reproduction/03-gcs/round-2/README.md) matched the published test counts and reached 68.40% accuracy and 64.49% macro F1. [Round 3](01-reproduction/03-gcs/round-3/README.md) reached 84.50% baseline accuracy and 85.31% with alternative checkpoint selection. The paper reports 94% accuracy and 62% macro F1.

**[GCS final report](01-reproduction/03-gcs/GCS-Final-Report.pdf)** · Round 4 averaged 78.55% accuracy and 65.24% macro F1 over seeds 43–45. Two seed-42 trials differed by 26.74 accuracy points.

| Project part | Question | Status |
|---|---|---|
| [A · Reproduce the paper](01-reproduction/README.md) | Can we reproduce the authors’ results on the same datasets? | Complete for one seed. See the [conclusions](01-reproduction/CONCLUSIONS.md) and the [Part A report](01-reproduction/Part-A-Report.pdf). |
| [B · Compare supervised models](02-supervised-learning/README.md) | Which classifier performs better with the same inputs? | Starting · [handoff](../docs/HANDOFF.md#-part-b--supervised-learning) |
| [C · Compare feature selection](03-feature-selection/README.md) | Which method identifies the most useful inputs? | Starting · [handoff](../docs/HANDOFF.md#-part-c--feature-selection) |

The three scenarios inside each part are Access Point (UAV2), UAV (UAV1) and Ground Control Station (UAV3). The folder order follows the team’s experiment order.

[Selected Round 2 code and evidence](01-reproduction/01-access-point/round-2/README.md) · [Verification and sources](01-reproduction/resources/README.md)
