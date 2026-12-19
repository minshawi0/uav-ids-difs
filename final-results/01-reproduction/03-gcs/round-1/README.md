# Ground Control Station · Round 1

**The data counts matched Table 6. The accuracy in Table 11 did not.** The CNN correctly classified 44,001 of 56,052 test rows. Its macro F1 was 2.59 percentage points above the reported figure, while its accuracy was 15.50 points lower.

| Comparison | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| [Paper, Table 11](https://doi.org/10.3390/drones10070503) | 74,779 | 94.00% | 62.00% |
| Round 1 | 56,052 | 78.50% | 64.59% |

![Validation loss and model comparison](comparison.png)

## Where the model went wrong

Two types of mistakes accounted for 11,813 of the 12,051 errors (98.0%).

| Actual class | Predicted class | Mistakes | Actual class size |
|---|---|---:|---:|
| DoS | De-authentication | 8,674 | 30,991 |
| Scanning | Reconnaissance | 3,139 | 6,658 |

DoS alone made up more than half the test set. Accuracy counts every row equally, so missing 28% of those cases had a large effect. Macro F1 gives each of the ten classes equal weight. Evil Twin had only six test cases, so its score is particularly uncertain.

[Confusion matrix](confusion.csv) · [Class scores and support](classes.csv) · [Comparison](comparison.csv)

## What we checked

The [Colab notebook](GCS-Round-1.ipynb) used the original [Figshare workbook](../README.md), 84 positional inputs, seed 42 and the Table 8 preset. Some headers appear misaligned. We retained the original order and encoded A and C as addresses. The target split was 70/15/15. Grouping identical inputs produced 261,743 training, 56,096 validation and 56,052 test rows. The paper tested 18,727 more rows. The difference in test size alone cannot explain the accuracy gap.

The lowest validation loss was at epoch 8. Training stopped after epoch 13. We verified the checkpoint digest, matched the saved row indices to the prepared partitions, checked that identical inputs did not cross partitions, and evaluated the saved weights on CPU. All 100 confusion matrix entries matched the uploaded run.

[Model](best.pt) · [Settings](settings.json) · [History](learning.csv) · [Checks](checks.json) · [Manifest](stats.json) · [Source headers](source_headers.json)

The notebook rebuilds the fitted preprocessor. The original joblib file remains in the Colab ZIP.
