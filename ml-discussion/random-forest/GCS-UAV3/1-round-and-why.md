# GCS (UAV3-IDS) · Random Forest

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Round used:** the only one, seed 42. The team ran the forest once per device, got a better clean score than the CNN, and kept it. There are no other rounds to compare.
**Data:** exactly the CNN's selected split (261,743 training rows, 74,779 test rows, 84 features, 10 classes), so the comparison is fair.

## Clean results

| Test score | Random Forest | CNN |
|---|---:|---:|
| Accuracy | **96.82%** | 90.33% |
| Macro precision | **76.54%** | 66.55% |
| Macro recall | **81.68%** | 78.15% |
| Macro F1 | **78.30%** | 67.36% |

**The biggest gain of the three devices, with one serious gap: it never detects De-authentication (see the class table).** Accuracy is 6.5 points higher and macro F1 is 10.9 points higher than the best CNN run. It is also above the paper's CNN (94% and 62%).

## Scores by class (2,380 mistakes)

![F1 for each class, both models](../../figures/gcs-class-f1.png)

| Class | Precision | Recall | Forest F1 | CNN F1 | Test rows |
|---|---:|---:|---:|---:|---:|
| Benign | 73.08% | 100.00% | **84.44%** | 76.60% | 19 |
| Bruteforce | 100.00% | 99.95% | **99.98%** | 99.78% | 2,032 |
| DDoS | 100.00% | 100.00% | **100.00%** | 100.00% | 18,773 |
| De-authentication | 0.00% | 0.00% | **0.00%** | 5.70% | 264 |
| DoS | 99.37% | 99.94% | **99.65%** | 96.39% | 41,337 |
| Evil Twin | 58.33% | 58.33% | **58.33%** | 10.67% | 12 |
| Fake Landing | 82.86% | 88.78% | **85.71%** | 74.62% | 98 |
| MITM | 94.37% | 94.94% | **94.65%** | 83.02% | 494 |
| Reconnaissance | 58.64% | 96.85% | **73.05%** | 57.74% | 2,857 |
| Scanning | 98.73% | 77.98% | **87.14%** | 69.08% | 8,893 |

- **It misses every De-authentication attack: 0 of 264 caught.** All 264 are called DoS. The CNN caught 87 of them (33%).
- **Why accuracy still rises:** the CNN wrongly called 2,704 DoS rows De-authentication, and the forest does this only 17 times. DoS has 41,337 test rows and De-authentication has 264, so siding with DoS wins on accuracy.
- Scanning mistaken for Reconnaissance is the largest error (1,952 rows), but it is less than half the CNN's 4,177.

> Suggested wording: "The forest is more accurate overall, but it cannot detect De-authentication on GCS at all."

## Under attack, before retraining

Share of correctly classified rows that stay correct after the attack (ε = 0.03):

| Attack | Forest, attack copied from the CNN | CNN, attacked directly | Forest, attacked directly |
|---|---:|---:|---:|
| All features, FGSM | 95.01% | 91.95% | 93.6% |
| All features, BIM | 95.72% | 91.36% | 93.6% |
| Top-10 features only | 99.08–99.98% | 98.65–99.40% | 96.6–99.3% |

## After adversarial retraining

| Attack | Forest, copied attack | CNN, copied attack | Forest, direct attack | CNN, direct attack |
|---|---:|---:|---:|---:|
| All features, FGSM | 100% | 100% | 37.1% | 43.79% |
| All features, BIM | 100% | 100% | 36.8% | 59.84% |
| Top-10 features only | 100% | 99.76–100% | 60.3–92.6% | 62.43–95.35% |

- **Clean accuracy survives retraining.** The forest stays at 96.71–96.84%. The CNN falls as low as 56.44%.
- **Retraining made the direct attack worse, not better:** 93.6% before and about 37% after, with all features. Do not claim that retraining makes this forest robust.

**How to read these tables**
- A forest has no gradients, so FGSM and BIM can't be built on it. They are built on the CNN and replayed on the forest ("copied").
- The forest's "direct" attack is a random search on up to 1,000 rows with 100 tries each. The CNN's is a real gradient attack. The two direct columns are different attacks, so don't rank the models with them.

## Which features matter most

| Rank | SHAP + FPC | LIME + FPC |
|---:|---|---|
| 1 | `field_14` | `field_51` |
| 2 | `field_15` | `field_19` |
| 3 | `field_16` | `field_15` |
| 4 | `field_83` | `field_10` |
| 5 | `field_71` | `field_83` |
| 6 | `field_10` | `field_14` |
| 7 | `field_72` | `field_24` |
| 8 | `field_81` | `field_71` |
| 9 | `field_19` | `field_16` |
| 10 | `field_58` | `field_18` |

- SHAP and LIME agree on 7 of the 10 features.
- Only 3 of the SHAP list are also in the CNN's IG list, so the two models rely on different features.
- FPC is zero for 64 of the 76 ranked features. It affects the order of a few features only.
- The names are positions because the workbook's headers look shifted. We can't say with confidence what each field means.
- Identifier and clock columns were left out of this ranking, but the forest still uses them.

## Why Random Forest

- It is a strong, simple baseline for table data, and it does not depend on column order as the CNN does.
- It trains quickly and needs little tuning.
- It averages 100 trees, which reduces overfitting compared with one tree.

## Limits to admit

- The CNN needed five trials because it was unstable (63.59% to 90.33%). The forest was run **once**, so we cannot yet say it is more stable.
- De-authentication is never detected, and Evil Twin has only 12 test rows.
- The forest keeps identifier and time columns, like the CNN. For UAV we showed that they inflate the score a lot. We have not tested this for this device.
- It was kept because of its test score, with no second round.

Raw results: `ml-discussion/random-forest/results/GCS-UAV3/`
