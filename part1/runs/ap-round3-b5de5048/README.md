# Access Point · Round 3

[Professor summary for Rounds 1–3](AP-Baseline-Rounds-1-3.pdf) · [Notebook](../../AP-Round-3.ipynb) · [Paper, Table 10](https://doi.org/10.3390/drones10070503)

**Partial reproduction.** Round 2 nearly matched the published accuracy. None of the three repeat runs reached it. This closes the AP clean CNN baseline. DIFS and robustness evaluation remain separate work.

| Run | Test records | Accuracy | Macro F1 | Best epoch | Stopped |
|---|---:|---:|---:|---:|---:|
| Published | 126,248 | 96.00% | 97.00% | — | — |
| [Round 1](../ap-keep-ids-table8-35be786e/) | 94,686 | 96.85% | 96.99% | 5 | 10 |
| [Round 2](../ap-round2-table8-80dc3476/) | 126,248 | 95.99% | 94.63% | 1 | 6 |
| [Seed 43](seed-43/) | 126,248 | 94.09% | 93.30% | 1 | 6 |
| [Seed 44](seed-44/) | 126,248 | 94.49% | 86.49% | 7 | 12 |
| [Seed 45](seed-45/) | 126,248 | 93.81% | 88.97% | 3 | 8 |
| **Round 3 mean** | **126,248 per run** | **94.13%** | **89.59%** | — | — |

Round 3 used the same model settings and the same records as Round 2. Training seeds changed the initial weights and training order. The sample standard deviations were 0.34 percentage points for accuracy and 3.45 points for macro F1. The repeat average excludes Rounds 1 and 2. The authors’ original row assignments are unknown.

All three models found all four Reconnaissance cases. They also incorrectly classified 1, 92 and 14 other records as Reconnaissance, respectively. This class had F1 scores of 88.89%, 8.00% and 36.36%. Macro F1 gives each class equal weight, which helps explain why the highest accuracy coincided with the lowest macro F1.

[Class F1 across runs](class-f1.csv) · [Summary statistics](comparison.csv) · [Data manifest](stats.json)

![Validation and test results](comparison.png)

## Reproduction and checks

The notebook's first three sections download the source, build the split and fit the preprocessing state. The split seed is 42. The 441,867 training, 63,124 validation and 126,248 test row indices match Round 2 exactly. Each seed directory holds its own settings, checkpoint, scores, history and confusion matrix. The serialized preprocessor remains in the original ZIP, outside GitHub. Regenerate it in section 3 before using the checkpoints.

Independent CPU evaluation of the three saved models reproduced every confusion matrix cell and the summary scores. This verifies the saved predictions on a fixed dataset. It does not demonstrate generalization to new captures.

Original archive SHA-256 · e6b1cfcdba15c29094c188b86aaecfbfe7ffa6673b6195e41d615a79d544fddd
