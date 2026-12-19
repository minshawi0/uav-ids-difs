# Ground Control Station · Round 2

**The test counts match Table 11. We did not reproduce its accuracy.** The saved model classified 51,151 of 74,779 cases correctly. Accuracy was 25.60 percentage points below the paper, while macro F1 was 2.49 points higher.

| Run | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| [Paper, Table 11](https://doi.org/10.3390/drones10070503) | 74,779 | 94.00% | 62.00% |
| [Round 1](../round-1/README.md) | 56,052 | 78.50% | 64.59% |
| Round 2 | 74,779 | 68.40% | 64.49% |

![Validation loss and scores](comparison.png)

## Did the extra test rows explain the drop?

No. Using the saved Round 2 weights, we matched worksheet row numbers against the Round 1 test set. Accuracy was nearly identical on the original and added rows.

| Round 2 test subset | Correct | Total | Accuracy | DoS predicted as De-authentication |
|---|---:|---:|---:|---:|
| Original Round 1 test rows | 38,311 | 56,052 | 68.35% | 14,397 |
| Added from Round 1 validation | 12,840 | 18,727 | 68.56% | 4,791 |

On the shared rows, DoS errors of this kind increased from 8,674 to 14,397. Across the full test set they account for 19,188 of 23,628 errors (81.2%). Another 4,177 Scanning cases were classified as Reconnaissance. Accuracy weights each row equally, so the large DoS class matters more to accuracy than to macro F1.

## What to check next

The [training history](learning.csv) shows that epoch 19 had the lowest class-weighted validation loss but only 68.75% validation accuracy. Epoch 17 reached 86.25% validation accuracy. The notebook retained only epoch 19. We cannot infer epoch 17 test scores. A follow-up could compare both checkpoint rules using validation data before evaluating on fresh held-out data.

## Verification and limits

The [notebook](GCS-Round-2.ipynb) kept 261,743 training rows and 84 inputs. It reserved 37,369 validation rows and matched all ten published test counts by design. The authors’ exact test records are unknown. Some test rows previously helped select Round 1’s checkpoint. Treat the comparison as exploratory.

We verified the weight digest and the three row-index files, checked for identical inputs across partitions and evaluated the saved model on CPU without retraining. All 100 confusion matrix entries matched. The run completed 20 epochs with seed 42.

[Class scores](classes.csv) · [Confusion matrix](confusion.csv) · [Comparison](comparison.csv) · [Weights](best.pt) · [Settings](settings.json) · [Checks](checks.json) · [Manifest](stats.json)

The notebook rebuilds the fitted preprocessor. The joblib file remains in the original ZIP.
