# Access Point (UAV2-IDS) · Round 2

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Used model:** Round 2, seed 42, saved at **epoch 1**, stopped at epoch 6.
**Test result:** 95.99% accuracy, 94.63% macro F1 on 126,248 rows. The paper reports 96% and 97% on the same number of rows.

## Why this one

1. **Same test counts as the paper.** The total and all 11 class counts match Table 10.
2. **Closest scores among the runs with those counts.** Accuracy is 0.01 points from the paper.

**It was not chosen for the highest score.** Round 1 scored higher on both measures, but on a test set with 31,562 fewer rows.

## What changed in each round

| Run | What changed | Test rows | Accuracy | Macro F1 |
|---|---|---:|---:|---:|
| Round 1 | Paper's written split, 70/15/15 | 94,686 | 96.85% | 96.99% |
| Round 1 repeat | Second run on the same split | 94,686 | 96.20% | 96.63% |
| **Round 2** | **New 70/10/20 split** | **126,248** | **95.99%** | **94.63%** |
| Round 3 · seed 43 | Round 2 data, new seed | 126,248 | 94.09% | 93.30% |
| Round 3 · seed 44 | Round 2 data, new seed | 126,248 | 94.49% | 86.49% |
| Round 3 · seed 45 | Round 2 data, new seed | 126,248 | 93.81% | 88.97% |

- **Round 1 → 2:** a 20% stratified test split reproduced every class count in the paper's Table 10, so we changed the split. The 10% for validation was our choice. The model and settings did not change.
- **Round 2 → 3:** we kept the same rows and changed only the training seed, to see if the result repeats.

## The weakness to say openly

The three repeats averaged **94.13% ± 0.34** accuracy and **89.59% ± 3.45** macro F1. None of them reached Round 2's scores.

> Suggested wording: "One run matched the paper's accuracy on the same class counts. Repeats averaged about two points lower, so we call it a partial reproduction."

## Why is the best epoch the first one?

The weighted validation loss was 0.053 at epoch 1, then between 5 and 23. Accuracy stayed between 94.8% and 96.0% throughout. So the loss jumped while accuracy hardly moved.

The likely reason is Reconnaissance. It has 14 training rows and only 2 validation rows, and those two rows carry about 9% of the whole validation loss. One confident mistake there can raise the loss sharply. We did not test this directly.

## Where it makes mistakes (5,059 errors)

**4,823 errors (95.3%) are De-authentication rows predicted as DDoS.** That is why DDoS precision is only 56%.

Part of this comes from the data: 3,681 test rows (2.9%) have the same features as a training row with a *different* label. No model can get every row right. The best possible accuracy on this test set is about 99.56%.

Reconnaissance has only 4 test rows. The model caught all four but raised 2 false alarms, giving 80% F1. That accounts for about 1.82 of the 2.37 points we are below the paper's macro F1.

## Scores by class

![F1 for each class, both models](../../figures/ap-class-f1.png)

| Class | Precision | Recall | F1 | Test rows |
|---|---:|---:|---:|---:|
| Brute-Force | 100% | 99.88% | 99.94% | 34,502 |
| DDoS | 56.37% | 98.70% | 71.76% | 6,318 |
| De-authentication | 99.72% | 84.47% | 91.46% | 31,098 |
| DoS | 99.96% | 100% | 99.98% | 4,722 |
| Evil Twin | 99.80% | 99.85% | 99.83% | 2,007 |
| Fake Landing | 98.16% | 99.84% | 98.99% | 4,917 |
| MITM | 99.50% | 99.70% | 99.60% | 1,003 |
| Normal | 99.98% | 99.67% | 99.83% | 25,908 |
| Reconnaissance | 66.67% | 100% | 80.00% | 4 |
| Replay | 99.65% | 99.82% | 99.74% | 1,705 |
| Scanning | 99.70% | 99.98% | 99.84% | 14,064 |

Source in the repo: `final-results/01-reproduction/01-access-point/round-2/`
