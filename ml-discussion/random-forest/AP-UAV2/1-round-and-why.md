# Access Point (UAV2-IDS) · Random Forest

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Round used:** the only one, seed 42. The team ran the forest once per device, got a better clean score than the CNN, and kept it. There are no other rounds to compare.
**Data:** exactly the CNN's selected split (441,867 training rows, 126,248 test rows, 50 features, 11 classes), so the comparison is fair.

## Clean results

| Test score | Random Forest | CNN |
|---|---:|---:|
| Accuracy | **97.45%** | 95.99% |
| Macro precision | **96.95%** | 92.68% |
| Macro recall | **98.41%** | 98.36% |
| Macro F1 | **97.53%** | 94.63% |

**Better on every clean score.** It is also slightly above the paper's CNN (96% and 97%).

## Scores by class (3,218 mistakes)

![F1 for each class, both models](../../figures/ap-class-f1.png)

| Class | Precision | Recall | Forest F1 | CNN F1 | Test rows |
|---|---:|---:|---:|---:|---:|
| Brute-Force | 100.00% | 100.00% | **100.00%** | 99.94% | 34,502 |
| DDoS | 68.43% | 91.15% | **78.17%** | 71.76% | 6,318 |
| De-authentication | 98.07% | 91.45% | **94.65%** | 91.46% | 31,098 |
| DoS | 100.00% | 100.00% | **100.00%** | 99.98% | 4,722 |
| Evil Twin | 100.00% | 99.95% | **99.98%** | 99.83% | 2,007 |
| Fake Landing | 100.00% | 100.00% | **100.00%** | 98.99% | 4,917 |
| MITM | 100.00% | 100.00% | **100.00%** | 99.60% | 1,003 |
| Normal | 99.99% | 100.00% | **100.00%** | 99.83% | 25,908 |
| Reconnaissance | 100.00% | 100.00% | **100.00%** | 80.00% | 4 |
| Replay | 100.00% | 100.00% | **100.00%** | 99.74% | 1,705 |
| Scanning | 100.00% | 100.00% | **100.00%** | 99.84% | 14,064 |

- **Almost every mistake is between two classes.** 2,657 De-authentication rows were called DDoS and 559 went the other way. That is 3,216 of the 3,218 errors.
- The CNN has the same main problem, with 4,823 De-authentication rows called DDoS. The forest reduces it but does not solve it.
- Some of these rows have identical features and different labels, so part of the error can't be fixed.
- All four Reconnaissance rows were caught with no false alarms. That alone adds 1.8 points of macro F1 over the CNN, from only four test rows.

## Under attack, before retraining

Share of correctly classified rows that stay correct after the attack (ε = 0.03):

| Attack | Forest, attack copied from the CNN | CNN, attacked directly | Forest, attacked directly |
|---|---:|---:|---:|
| All features, FGSM | 89.47% | 94.54% | 58.1% |
| All features, BIM | 89.75% | 94.32% | 58.1% |
| Top-10 features only | 99.97–99.98% | 99.13–99.41% | 100% |

## After adversarial retraining

| Attack | Forest, copied attack | CNN, copied attack | Forest, direct attack | CNN, direct attack |
|---|---:|---:|---:|---:|
| All features, FGSM | 100% | 99.98% | 71.4% | 88.43% |
| All features, BIM | 100% | 99.97% | 70.9% | 86.24% |
| Top-10 features only | 100% | 99.96–100% | 96.3–98.0% | 95.20–97.40% |

- **With all features attacked, the original forest is about 5 points weaker than the CNN.** With only the top ten attacked, it is slightly stronger.
- Clean accuracy stays at 97.39–97.58% after retraining.

**How to read these tables**
- A forest has no gradients, so FGSM and BIM can't be built on it. They are built on the CNN and replayed on the forest ("copied").
- The forest's "direct" attack is a random search on up to 1,000 rows with 100 tries each. The CNN's is a real gradient attack. The two direct columns are different attacks, so don't rank the models with them.

## Which features matter most

| Rank | SHAP + FPC | LIME + FPC |
|---:|---|---|
| 1 | `frame.len` | `frame.len` |
| 2 | `frame.encap_type` | `frame.encap_type` |
| 3 | `udp.dstport` | `wlan.fc.retry` |
| 4 | `wlan.fcs.bad_checksum` | `wlan.fcs.bad_checksum` |
| 5 | `radiotap.datarate` | `udp.dstport` |
| 6 | `wlan.fc.retry` | `radiotap.datarate` |
| 7 | `udp.srcport` | `frame.time_delta_displayed` |
| 8 | `frame.time_delta_displayed` | `radiotap.dbm_antsignal` |
| 9 | `radiotap.dbm_antsignal` | `radiotap.channel.freq` |
| 10 | `udp.length` | `wlan.fc.moredata` |

- SHAP and LIME agree on 8 of the 10 features.
- 4 of the SHAP list are also in the CNN's IG list.
- **FPC is zero for 26 of the 27 ranked features** (all except `radiotap.length`). The "dual" ranking is therefore really a SHAP or LIME ranking on this device.
- Identifier and clock columns were left out of this ranking, but the forest still uses them.

## Why Random Forest

- It is a strong, simple baseline for table data, and it does not depend on column order as the CNN does.
- It trains quickly and needs little tuning.
- It averages 100 trees, which reduces overfitting compared with one tree.

## Limits to admit

- One seed only. The CNN repeats on this device varied (93.81% to 95.99%), so the forest needs repeats too.
- 2.9% of test rows have the same features as a training row with a different label, so no model can exceed about 99.56%.
- The forest keeps identifier and time columns, like the CNN. For UAV we showed that they inflate the score a lot. We have not tested this for this device.
- It was kept because of its test score, with no second round.

Raw results: `ml-discussion/random-forest/results/AP-UAV2/`
