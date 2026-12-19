# Access Point · Missing-data results

**With 10% of readings randomly missing, accuracy fell by 4.29 percentage points and macro F1 fell by 8.78 points.** All nine Colab trials matched the [local CPU reference](../reference-summary.csv).

| Additional missing cells | Accuracy | Macro F1 | Accuracy drop (points) | Macro F1 drop (points) |
|---|---:|---:|---:|---:|
| Clean | 95.99% | 94.63% | 0 | 0 |
| 1% | 95.63% | 93.94% | 0.36 | 0.69 |
| 5% | 94.01% | 90.22% | 1.98 | 4.42 |
| 10% | 91.70% | 85.85% | 4.29 | 8.78 |

![Accuracy and macro F1 by missing-cell rate](robustness.png)

The [notebook](../AP-Robustness.ipynb) used the fixed Round 2 CNN on all 126,248 test rows. Each rate averages three random masks across the 50 inputs, using seeds 42–44. Within each seed the larger masks include the smaller ones. Training medians and modes filled the gaps. Error bars show one sample standard deviation across masks. The clean baseline was measured once.

Macro F1 gives each class equal weight. Reconnaissance has just four test examples, which limits conclusions about that class. This supplemental check measures random data loss. The paper’s adversarial evaluation remains open.

## Verification

The source, checkpoint, split and schema hashes matched. We verified the number of missing cells for each seed and rate, recomputed accuracy and macro F1 from the class metrics and checked the averages, standard deviations and drops. All 110 class records matched the reference despite library version differences. The recorded device was CPU.

[Trial scores](runs.csv) · [Summary](summary.csv) · [Class scores and support](classes.csv) · [Settings and checks](checks.json)

AP-Robustness.zip SHA-256 `9d61ae3edfd4860dddd99797ad3daa99e02bfd8180e0f8bff38334d0eeeca650`
