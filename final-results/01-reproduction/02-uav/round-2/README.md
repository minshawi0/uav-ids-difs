# UAV Round 2 · Clean CNN with 20% testing

**Both scores match Table 9 at whole-percent precision.** We classified 163,213 of 169,513 test rows correctly. Our test set had 31 more rows than the paper’s. We cannot confirm identical records or claim an exact reproduction.

| Comparison | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| [Paper, Table 9](https://doi.org/10.3390/drones10070503) | 169,482 | 96.00% | 86.00% |
| [Round 1](../round-1/README.md) | 126,548 | 96.63% | 95.27% |
| **Round 2** | **169,513** | **96.28%** | **85.97%** |

![Validation loss and comparison of UAV scores](comparison.png)

## Why macro F1 fell

Each of the 13 classes contributes equally to macro F1. Both test sets contained the same single Reconnaissance example. Round 1 classified it correctly. Round 2 called it Scanning. The resulting change from 100% to 0% for that class accounts for **7.69 of the 9.30 percentage points** lost in macro F1. A single example cannot establish how reliably the model detects Reconnaissance.

Most errors by volume came from a different class. The model classified 4,992 MITM rows as Fake Landing, accounting for 79.2% of the 6,300 errors.

[Class scores and counts](classes.csv) · [Confusion matrix](confusion.csv) · [Comparison](comparison.csv)

## What changed and what we verified

We kept all 594,339 training rows and moved 42,965 validation examples into the test set by class. That left 83,713 validation rows. Testing covered approximately 20% of retained rows. The comparison is exploratory because some Round 2 test rows influenced checkpoint selection in Round 1.

The [notebook](UAV-Round-2.ipynb) retained identifiers, 44 inputs and seed 42. Training used batches of 2,048 with a 20-epoch limit. Validation loss was lowest at epoch 4. Five further epochs without improvement triggered early stopping at epoch 9.

We checked the saved weights against their digest and matched all three row-index files to the independently prepared partitions. No identical feature-label pair crossed partitions. CPU evaluation of the saved checkpoint reproduced every confusion matrix count and both headline scores without retraining.

[Settings](settings.json) · [Learning history](learning.csv) · [Checks](checks.json) · [Weights](best.pt) · [Data manifest](stats.json)

The notebook rebuilds the fitted preprocessor. The joblib file remains in the original Colab ZIP.
