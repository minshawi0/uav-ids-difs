# UAV Round 1 · Clean CNN

**The model classified 122,281 of 126,548 test rows correctly.** Both scores exceeded the published figures on our split. The paper evaluated 42,934 more rows, so the scores alone cannot establish that our model performs better.

| Comparison | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| [Paper, Table 9](https://doi.org/10.3390/drones10070503) | 169,482 | 96.00% | 86.00% |
| Earlier UAV pilot, one epoch | 126,548 | 94.58% | 78.17% |
| **Round 1, epoch 17** | **126,548** | **96.63%** | **95.27%** |

![Validation loss and UAV score comparison](comparison.png)

## Where the model struggled

Of 4,267 mistakes, 3,741 were MITM traffic classified as Fake Landing. The model detected all 3,608 actual Fake Landing rows, but only 49% of its Fake Landing predictions were correct. Reconnaissance had just one test example. Its perfect score carries the same weight in macro F1 as a class with thousands of examples.

[Scores and class sizes](classes.csv) · [Confusion matrix](confusion.csv) · [Comparison data](comparison.csv)

## How we checked the result

The [notebook](UAV-Round-1.ipynb) used 44 inputs including identifiers, 13 classes and seed 42. The target split was 70% training, 15% validation and 15% testing. After removing duplicate feature-label pairs across partitions, the saved counts were 594,339 / 126,678 / 126,548.

The GPU run completed 20 epochs with batches of 2,048 and patience 5. Epoch 17 had the lowest validation loss. We checked the checkpoint digest and all three row-index files against the saved run and verified split. A separate CPU evaluation of the saved weights reproduced the entire confusion matrix without retraining.

[Run settings](settings.json) · [Training history](learning.csv) · [Checks](checks.json) · [Model weights](best.pt) · [Data manifest](stats.json)

The notebook rebuilds the fitted preprocessor from the source data. The original joblib file remains in the Colab ZIP.
