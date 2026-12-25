# UAV (UAV1-IDS) · Round 2

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Used model:** Round 2, seed 42, saved at **epoch 4**, stopped at epoch 9.
**Test result:** 96.28% accuracy, 85.97% macro F1 on 169,513 rows. The paper reports 96% and 86% on 169,482 rows.

## Why this one

1. **Fair test size.** Round 2 has only 31 more test rows than the paper. Round 1 had 42,934 fewer.
2. **Both scores match the paper** when rounded to whole percentages.

**It was not chosen for the highest score.** Round 1 scored higher on both measures. We were reproducing the paper, so we kept the round tested under the closest conditions.

## What changed in each round

| | Round 1 | **Round 2** |
|---|---:|---:|
| Split (train / validation / test) | 70 / 15 / 15 | **70 / 10 / 20** |
| Train rows | 594,339 | **594,339 (same rows)** |
| Validation rows | 126,678 | **83,713** |
| Test rows | 126,548 | **169,513** |
| Best epoch / epochs run | 17 / 20 | **4 / 9** |
| Accuracy | 96.63% | **96.28%** |
| Macro F1 | 95.27% | **85.97%** |

- **Round 1** followed the split written in the paper's text (70/15/15).
- **Round 2** moved 42,965 validation rows into the test set, class by class, because the paper's Table 9 shows about 20% test data.
- The features, model and training settings did not change. The CNN was trained again from the start.

## Why did macro F1 drop 9.3 points when accuracy barely moved?

Mostly because of **one test row**. Reconnaissance has a single test example.
- Round 1 got it right, so that class scored 100%.
- Round 2 called it Scanning, so that class scored 0%.
- With 13 equal classes, this costs 100 / 13 = **7.69 of the 9.30 points**.

One example cannot show whether the model detects Reconnaissance. The match with the paper's 86% therefore also depends heavily on this one row.

## Where it makes mistakes (6,300 errors)

| Real class | Predicted as | Count | Share of errors |
|---|---|---:|---:|
| MITM | Fake Landing | 4,992 | 79.2% |
| Replay | De-authentication | 953 | 15.1% |
| De-authentication | Replay | 272 | 4.3% |

Every real Fake Landing row was caught (recall 100%), but only 49% of Fake Landing alarms were correct.

## Scores by class

![F1 for each class, both models](../../figures/uav-class-f1.png)

| Class | Precision | Recall | F1 | Test rows |
|---|---:|---:|---:|---:|
| Brute-Force | 100% | 99.90% | 99.95% | 35,339 |
| DDoS | 100% | 99.99% | 99.99% | 38,805 |
| De-authentication | 73.62% | 90.63% | 81.24% | 2,934 |
| DoS | 85.42% | 100% | 92.13% | 246 |
| Fake Landing | 49.07% | 100% | 65.83% | 4,832 |
| GPS Jamming | 100% | 100% | 100% | 8,357 |
| ICMP Flooding | 100% | 100% | 100% | 9,551 |
| MITM | 99.94% | 83.61% | 91.05% | 30,450 |
| Normal | 100% | 100% | 100% | 1,278 |
| Reconnaissance | 0% | 0% | 0% | 1 |
| Replay | 94.01% | 81.74% | 87.44% | 5,219 |
| Scanning | 99.94% | 100% | 99.97% | 1,813 |
| UDP Flooding | 100% | 99.87% | 99.94% | 30,688 |

## Limits to admit

- Only one training seed was tried, so we don't know how much the score varies.
- Some Round 2 test rows were validation rows in Round 1, and the round was chosen after seeing test scores.
- The total is close to the paper's, but 12 of the 13 class counts differ from its table.

Source in the repo: `final-results/01-reproduction/02-uav/round-2/`
