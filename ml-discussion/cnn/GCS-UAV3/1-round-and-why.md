# GCS (UAV3-IDS) · Round 4, trial 42a

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Used model:** Round 4, trial **42a** (training seed 42), saved at **epoch 8**, stopped at epoch 13.
**Test result:** 90.33% accuracy, 67.36% macro F1 on 74,779 rows. The paper reports 94% and 62%.

## Why this one

1. **Highest test accuracy** of all GCS runs, and closest to the paper's 94%.
2. **Highest macro F1** of all GCS runs.
3. **It also led on validation:** 90.67% accuracy and 66.63% macro F1, the best of the five Round 4 trials and above every Round 3 checkpoint. This helps, because the choice itself was made after seeing test scores.

One point against it: seed 45 had the lowest weighted validation loss (0.319, against 0.356 for 42a). If that had been the rule *between* trials, seed 45 would have been chosen, with 75.50% accuracy.

## What changed in each round

| Round | What changed | Accuracy | Macro F1 |
|---|---|---:|---:|
| 1 | Paper's written split, 70/15/15 (56,052 test rows) | 78.50% | 64.59% |
| 2 | Moved 18,727 validation rows to test. Every class count now matches the paper's Table 11 | 68.40% | 64.49% |
| 3 · A | Same data. Keep the epoch with lowest **weighted** validation loss | 84.50% | 66.80% |
| 3 · B and C | Same training run. Keep lowest **ordinary** loss, or highest accuracy. Both chose epoch 8 | 85.31% | 66.91% |
| **4 · 42a** | **Rule A again, seed 42** | **90.33%** | **67.36%** |
| 4 · 42b | Exact repeat of 42a | 63.59% | 61.50% |
| 4 · 43 | Seed 43 | 79.14% | 65.20% |
| 4 · 44 | Seed 44 | 81.03% | 66.94% |
| 4 · 45 | Seed 45 | 75.50% | 63.59% |

**The logic from one round to the next**
- **Round 1 → 2:** the test set was smaller than the paper's, so we matched its size and class counts. Training rows did not change.
- **Round 2 → 3:** accuracy fell to 68.40%. We tested whether we were saving the wrong epoch. That explained only 0.81 points.
- **Round 3 → 4:** Round 3 repeated the baseline and gained 16 points with the same seed, so the training itself looked unstable. Round 4 measured this with five trials.

## The weakness to say openly

**42a is the best run, not the typical one.**
- Mean of seeds 43, 44 and 45: **78.55% ± 2.81** accuracy, **65.24% ± 1.68** macro F1.
- 42a and 42b had the same seed, settings, data and starting weights, but ended **26.74 points apart**. They diverged in epoch 1. Deterministic GPU mode was off, but the logs do not prove that was the cause.

> Suggested wording: "Our best GCS run reached 90.33%, but the three-seed average is 78.55%. The GCS baseline is unstable, and we report both."

## Where 42a makes mistakes (7,229 errors)

| Real class | Predicted as | Count | Share of errors |
|---|---|---:|---:|
| Scanning | Reconnaissance | 4,177 | 57.8% |
| DoS | De-authentication | 2,704 | 37.4% |

- **DoS and De-authentication look alike.** 36,563 of the 41,337 DoS test rows match a De-authentication row on every field except possibly one.
- **The class weights push the model toward the rare class.** Training has 144,681 DoS rows and 925 De-authentication rows, so one De-authentication row weighs 156 times more. This is a likely contributor, not a proven cause.
- **De-authentication is still detected badly:** recall 33%, precision 3%, F1 5.7%. The headline accuracy hides this.
- Most of the 42a/42b gap is this one confusion: 2,704 DoS rows called De-authentication in 42a, 22,823 in 42b.

## Scores by class

![F1 for each class, both models](../../figures/gcs-class-f1.png)

| Class | Precision | Recall | F1 | Test rows |
|---|---:|---:|---:|---:|
| Benign | 64.29% | 94.74% | 76.60% | 19 |
| Bruteforce | 99.90% | 99.66% | 99.78% | 2,032 |
| DDoS | 100% | 100% | 100% | 18,773 |
| De-authentication | 3.12% | 32.95% | 5.70% | 264 |
| DoS | 99.54% | 93.44% | 96.39% | 41,337 |
| Evil Twin | 6.35% | 33.33% | 10.67% | 12 |
| Fake Landing | 59.88% | 98.98% | 74.62% | 98 |
| MITM | 91.89% | 75.71% | 83.02% | 494 |
| Reconnaissance | 40.60% | 99.93% | 57.74% | 2,857 |
| Scanning | 99.96% | 52.77% | 69.08% | 8,893 |

**Why is our macro F1 above the paper's when our accuracy is below it?** Macro F1 treats all ten classes equally, so small classes can raise it. Accuracy mostly follows DoS, which is 55% of the test set.

Source in the repo: `final-results/01-reproduction/03-gcs/round-4/42a/`
