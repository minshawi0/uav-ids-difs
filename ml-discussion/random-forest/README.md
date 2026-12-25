# Random Forest part · results and comparison with the CNN

[Overview: who says what](../OVERVIEW.md) · [Preprocessing](../preprocessing/README.md) · [DIFS](../difs/README.md) · [Attacks and final comparison](../attacks/README.md)

![Clean scores of both models](../figures/clean-scores.png)

Same layout as the CNN folder: which round and why, the code, and the code explained. The raw result files are in [results](results/).

| Device | Forest accuracy | CNN accuracy | Forest macro F1 | CNN macro F1 |
|---|---:|---:|---:|---:|
| [GCS-UAV3](GCS-UAV3/1-round-and-why.md) | **96.82%** | 90.33% | **78.30%** | 67.36% |
| [UAV-UAV1](UAV-UAV1/1-round-and-why.md) | **100.00%** ⚠️ | 96.28% | **92.31%** | 85.97% |
| [AP-UAV2](AP-UAV2/1-round-and-why.md) | **97.45%** | 95.99% | **97.53%** | 94.63% |

⚠️ The UAV score depends on identifier and time columns. Without them it is 95.86% accuracy and 78.76% macro F1.

## The fair conclusion

**Random Forest is better on clean data for all three devices, but it is not better at everything.** When all features are attacked, before any retraining:

| Device | Forest (FGSM / BIM) | CNN (FGSM / BIM) | Stronger |
|---|---:|---:|---|
| GCS | 95.01% / 95.72% | 91.95% / 91.36% | Can't tell: the forest scored higher on an easier test |
| UAV | 60.76% / 61.86% | 94.75% / 94.69% | CNN, by a lot |
| AP | 89.47% / 89.75% | 94.54% / 94.32% | CNN |

The forest had the *easier* test here: its attacks were built on the CNN and only replayed on it. It still lost on UAV and AP.

## Two gaps to say openly

- **GCS:** the forest catches **0 of 264** De-authentication attacks. It calls all of them DoS.
- **UAV:** the near-perfect score depends on identifier and time columns.

## Questions the professor may ask

**100% accuracy on UAV, but only 92.31% macro F1?**
There is one Reconnaissance row in the test set and the forest got it wrong. That class scores 0% and the other twelve about 100%, so 12 / 13 = 92.31%.

**Is the forest more robust than the CNN?**
We can't claim that. The attacks were built on the CNN, so the CNN faces a direct attack and the forest only a copied one. Even so, the forest does worse on UAV and AP. The separate direct attack on the forest is a weak random search.

**How did you handle uneven classes?**
Both models give rare classes more weight. The forest uses `balanced_subsample` on all three devices, chosen on validation data.

**Why does the forest beat the CNN on clean data?**
A forest splits on one feature at a time, which suits table data with mixed columns. The CNN assumes neighbouring columns are related, and here the column order has no such meaning. The forest may also use identifier columns more effectively, which is not a real advantage.

**Why is there only one round?**
The CNN rounds were spent finding the right split and checking stability. The forest reused the final split. It should still be repeated with seeds 43 and 44.

**Why SHAP instead of Integrated Gradients?**
Integrated Gradients needs gradients, and a forest has none.

**Is 100% after retraining real?**
Only against replayed attacks of the same kind it was trained on. Direct attacks give much lower numbers, for example 37% on GCS with all features.
