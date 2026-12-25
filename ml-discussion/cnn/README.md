# CNN part · which round we used for each device

[Overview: who says what](../OVERVIEW.md) · [Preprocessing](../preprocessing/README.md) · [DIFS](../difs/README.md) · [Attacks and final comparison](../attacks/README.md)

![Clean scores of both models](../figures/clean-scores.png)

The Random Forest part is in [../random-forest](../random-forest/README.md).

Everything needed for the machine learning discussion. Each folder has three files:

1. `1-round-and-why.md`: which round, what changed between rounds, why this one, results
2. `2-*_cnn.py`: the exact code of that round
3. `3-code-explained.md`: the code step by step, with line numbers

| Folder | Paper name | Round used | Accuracy (paper) | Macro F1 (paper) | Main reason |
|---|---|---|---:|---:|---|
| [GCS-UAV3](GCS-UAV3/1-round-and-why.md) | UAV3-IDS | **Round 4, trial 42a** | 90.33% (94%) | 67.36% (62%) | Best accuracy of all GCS runs |
| [UAV-UAV1](UAV-UAV1/1-round-and-why.md) | UAV1-IDS | **Round 2** | 96.28% (96%) | 85.97% (86%) | Test set is the paper's size, scores match the paper |
| [AP-UAV2](AP-UAV2/1-round-and-why.md) | UAV2-IDS | **Round 2** | 95.99% (96%) | 94.63% (97%) | Test set matches the paper's count in every class |

These are the models the rest of the project uses. The SHA-256 of each selected `best.pt` appears in the later feature-selection and robustness results.

## Don't get caught on this

**"We picked the round with the best accuracy" is only true for GCS.** For UAV and AP, Round 1 scored *higher*, and we still chose Round 2:

| Device | Round 1 accuracy / F1 | Round 2 accuracy / F1 |
|---|---:|---:|
| UAV | 96.63% / 95.27% | 96.28% / 85.97% |
| AP | 96.85% / 96.99% | 95.99% / 94.63% |

The goal was to reproduce the paper. Round 1 tested on 15% of the data, while the paper's result tables show about 20%. Round 2 tests on 20%, so it is the fair comparison.

## What is the same in all three

One CNN design, trained separately for each device because the inputs and classes differ.

| | UAV | AP | GCS |
|---|---:|---:|---:|
| Input features | 44 | 50 | 84 |
| Classes | 13 | 11 | 10 |
| Train rows | 594,339 | 441,867 | 261,743 |
| Validation rows | 83,713 | 63,124 | 37,369 |
| Test rows | 169,513 | 126,248 | 74,779 |
| Values after flatten | 1,280 | 1,536 | 2,560 |
| Trainable parameters | 914,957 | 1,045,515 | 1,569,546 |

- **Layers:** 3 convolution blocks (64, 128, 256 filters), then dense 512, dense 256, and the output layer.
- **Settings (paper's Table 8):** up to 20 epochs, batch 2,048, learning rate 0.001, dropout 0.3, early-stopping patience 5.
- **Loss:** cross-entropy weighted by 1 / class count, so rare attacks count more.
- **Chosen epoch:** the one with the lowest weighted validation loss.

## Questions the professor may ask

**Why a 1-D CNN on table data?**
It is the paper's model, and we were reproducing it. The filters slide across the feature columns of one record, not across time. Column order therefore affects what the model sees, which is a real limitation, and one reason to compare it with Random Forest.

**Why report macro F1 as well as accuracy?**
The classes are very uneven. Accuracy is dominated by the large classes. Macro F1 gives every class equal weight, so it shows failures on rare attacks.

**Is there data leakage?**
The fill values, category codes and scaler are fitted on training rows only, and no identical feature-and-label record appears in two splits. Two risks remain:
- The split is random, so very similar packets from the same capture can land in both train and test.
- The CNN keeps identifier and time columns (frame number, timestamps, IP addresses). It may partly memorise the capture, so the scores may not carry over to new traffic.

**Did you choose the rounds using the test set?**
Yes. The rounds were compared after seeing test scores, and the repo says so. Inside each run the epoch was chosen on validation data only. The scores are a comparison with the paper, not a clean estimate on unseen traffic.

**Why don't the numbers match the paper exactly?**
The authors' exact row split is not available. The paper also contradicts itself: it says 70/15/15, but its result tables show about 20% test. It gives patience 10 in the text and 5 in Table 8. We followed Table 8.

**Is the training repeatable?**
We fixed the seeds but not every GPU operation. AP repeats averaged 94.13%. GCS was unstable (63.59% to 90.33%). UAV was not repeated with other seeds.

**What is validation for, compared with test?**
Validation is checked after every epoch to choose the best epoch, lower the learning rate and stop early. Test is used once per run, at the end.
