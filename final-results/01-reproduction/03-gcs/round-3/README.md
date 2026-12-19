# GCS Round 3 · Does the checkpoint rule explain the gap?

**Only partly.** In one training run, switching from the baseline rule to either alternative improved test accuracy by 0.81 percentage points. Repeating the baseline itself improved accuracy by 16.10 points over Round 2. The reason for that larger change remains unresolved.

| Comparison | Epoch | Validation accuracy | Validation macro F1 | Test accuracy | Test macro F1 |
|---|---:|---:|---:|---:|---:|
| [Paper, Table 11](https://doi.org/10.3390/drones10070503) | — | — | — | 94.00% | 62.00% |
| [Round 2](../round-2/README.md) | 19 | 68.75% | — | 68.40% | 64.49% |
| [A · Minimum weighted loss](A/classes.csv) | 10 | 84.96% | 65.68% | 84.50% | 66.80% |
| [B · Minimum ordinary loss](B/classes.csv) | 8 | 85.77% | 66.12% | 85.31% | 66.91% |
| [C · Maximum accuracy](C/classes.csv) | 8 | 85.77% | 66.12% | 85.31% | 66.91% |

![Round 3 validation losses and test scores](comparison.png)

## What changed

All three rules used one training run with the same weighted training loss. Training stopped after 15 epochs. A is the designated baseline. B and C selected the same epoch, and their saved weights have identical SHA-256 digests. They count as one alternative model.

On the 37,369 validation rows, B/C correctly classified 300 more examples than A and improved macro F1 by 0.45 points. On the 74,779 test rows, B/C classified 63,797 correctly versus 63,191 for A. B/C reduced DoS cases called De-authentication from 7,170 to 6,516. The trade-off was catching 145 of 264 actual De-authentication cases instead of 154.

Round 2 misclassified 19,188 DoS cases as De-authentication. This dropped to 7,170 even under rule A in Round 3. The repeated run changed substantially despite the same seed and partitions. The results do not establish why. A controlled repeatability check would be needed before attributing the difference to any one setting.

## Interpretation and verification

B/C led on both validation accuracy and validation macro F1. They remain an exploratory alternative. Their test accuracy is 8.69 percentage points below Table 11 and macro F1 is 4.91 points higher. The test set was reused and matched the paper’s class counts by design. This is not an exact reproduction.

We checked the three row-index files against Round 2, verified no identical standardized inputs crossed partitions, recomputed the selected epochs from the history and checked the weight digests. Independent CPU evaluation of both distinct saved models reproduced all six validation and test confusion matrices exactly. The joblib preprocessor remains in the original ZIP and can be rebuilt by the notebook.

[Notebook](GCS-Round-3.ipynb) · [Selection data](selection.csv) · [Epoch history](learning.csv) · [Weight hashes](checkpoints.json) · [Settings](settings.json) · [A](A/) · [B](B/) · [C](C/)
