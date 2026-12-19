# GCS Round 4 · Stability

**The same seed did not reproduce the same score.** [42a](42a/) reached 90.33% accuracy, while [42b](42b/) reached 63.59%. The gap was 26.74 percentage points. The two runs had identical recorded settings, starting weight digests and data partitions. Their validation histories diverged in epoch 1, before checkpoint selection could play a role. Both ran on a Tesla T4 with deterministic execution disabled. The logs cannot pinpoint the cause.

[Final GCS report](../GCS-Final-Report.pdf) · [Notebook](GCS-Round-4.ipynb) · [Results](runs.csv) · [Repeat check](repeat_42.json) · [Across-seed statistics](across_seeds.csv)

| Run | Best epoch | Epochs run | Test accuracy | Macro F1 | DoS called De-authentication |
|---|---:|---:|---:|---:|---:|
| [42a](42a/) | 8 | 13 | 90.33% | 67.36% | 2,704 |
| [42b](42b/) | 5 | 10 | 63.59% | 61.50% | 22,823 |
| [43](43/) | 11 | 16 | 79.14% | 65.20% | 11,136 |
| [44](44/) | 17 | 20 | 81.03% | 66.94% | 9,716 |
| [45](45/) | 11 | 16 | 75.50% | 63.59% | 13,913 |

![Training histories and scores](comparison.png)

## What to report

The planned three-seed summary uses 43, 44 and 45 only. Mean accuracy was **78.55%** with a sample standard deviation of 2.81 percentage points. Mean macro F1 was **65.24%** with a sample standard deviation of 1.68 points. [Table 11](https://doi.org/10.3390/drones10070503) reports 94% and 62%. These runs did not reproduce the accuracy. The three-seed spread includes any variability in execution as well as the effect of changing seeds.

42b caught 148 more actual De-authentication cases than 42a but mislabeled 20,119 more DoS cases as De-authentication. This explains most of the accuracy swing. All five runs used Round 3 A's weighted validation loss rule. Results are exploratory because the test data were reused.

## Verification

The three row-index files matched Round 2. All 10 classes were present. No identical standardized inputs crossed partitions. We checked the five weight digests, recomputed the best epochs from validation loss and independently evaluated every checkpoint on CPU. All ten confusion matrices and reported validation and test scores matched. The original ZIP retains the fitted joblib file.
