# UAV (UAV1-IDS) · Random Forest

[Overview](../../OVERVIEW.md) · [Code explained](3-code-explained.md)

**Round used:** the only one, seed 42. The team ran the forest once per device, got a better clean score than the CNN, and kept it. There are no other rounds to compare.
**Data:** exactly the CNN's selected split (594,339 training rows, 169,513 test rows, 44 features, 13 classes), so the comparison is fair.

## Clean results

| Test score | Random Forest | CNN |
|---|---:|---:|
| Accuracy | **100.00%** | 96.28% |
| Macro precision | **92.30%** | 84.77% |
| Macro recall | **92.31%** | 88.90% |
| Macro F1 | **92.31%** | 85.97% |

**Near-perfect on paper, but read the next section before presenting it.**

## Why 100%? The question the professor will ask

I repeated the clean forest on this laptop with the same split and settings. It matched the team's run: 99.9994% accuracy with one mistake, against their 99.9988% with **two mistakes in 169,513 rows**. Macro F1 is 92.31% in both.

**Why is macro F1 only 92.31%?** The test set has a single Reconnaissance row, and the forest predicted it as Scanning. One class scores 0% and the other twelve score about 100%, and 12 / 13 = 92.31%.

**Why is it almost perfect?** The most important feature is `frame.time_relative`, the time since the capture started. IP address, frame number and clock fields are also high on the list. The likely explanation is that the forest recognises *when* or *from where* a packet was captured, instead of *what* the attack looks like.

I then removed the 19 identifier and clock columns that the DIFS step already excludes, and trained again:

| My rerun | Features | Accuracy | Macro F1 | Mistakes |
|---|---:|---:|---:|---:|
| All features | 44 | 99.9994% | 92.31% | 1 |
| Without identifiers and clocks | 25 | **95.86%** | **78.76%** | 7,020 |

Without them, Fake Landing nearly disappears (F1 5.4%, mostly called MITM) and DoS drops to 67%.

> Suggested wording: "The 100% is not realistic detection. Most of the gain comes from identifier and time columns. Without them the forest gets 95.86%."

The CNN also used these columns, so its 96.28% carries the same risk. We have not trained the CNN without them, so do not compare 95.86% with 96.28%.

## Scores by class (2 mistakes)

![F1 for each class, both models](../../figures/uav-class-f1.png)

| Class | Precision | Recall | Forest F1 | CNN F1 | Test rows |
|---|---:|---:|---:|---:|---:|
| Brute-Force | 100.00% | 100.00% | **100.00%** | 99.95% | 35,339 |
| DDoS | 100.00% | 100.00% | **100.00%** | 99.99% | 38,805 |
| De-authentication | 100.00% | 100.00% | **100.00%** | 81.24% | 2,934 |
| DoS | 100.00% | 100.00% | **100.00%** | 92.13% | 246 |
| Fake Landing | 100.00% | 100.00% | **100.00%** | 65.83% | 4,832 |
| GPS Jamming | 100.00% | 100.00% | **100.00%** | 100.00% | 8,357 |
| ICMP Flooding | 100.00% | 100.00% | **100.00%** | 100.00% | 9,551 |
| MITM | 100.00% | 100.00% | **100.00%** | 91.05% | 30,450 |
| Normal | 100.00% | 100.00% | **100.00%** | 100.00% | 1,278 |
| Reconnaissance | 0.00% | 0.00% | **0.00%** | 0.00% | 1 |
| Replay | 100.00% | 100.00% | **100.00%** | 87.44% | 5,219 |
| Scanning | 99.94% | 100.00% | **99.97%** | 99.97% | 1,813 |
| UDP Flooding | 100.00% | 100.00% | **100.00%** | 99.94% | 30,688 |

- Only two mistakes: the single Reconnaissance row was called Scanning, and one Brute-Force row was called MITM. Percentages are rounded, so Brute-Force shows as 100%.
- The CNN's main problem, MITM called Fake Landing (4,992 rows), disappears completely. As explained above, identifier and time columns do much of that work.

## Under attack, before retraining

Share of correctly classified rows that stay correct after the attack (ε = 0.03):

| Attack | Forest, attack copied from the CNN | CNN, attacked directly | Forest, attacked directly |
|---|---:|---:|---:|
| All features, FGSM | **60.76%** | 94.75% | 26.6% |
| All features, BIM | **61.86%** | 94.69% | 26.6% |
| Top-10 features only | 99.63–100% | 99.88–99.89% | 99.1–100% |

## After adversarial retraining

| Attack | Forest, copied attack | CNN, copied attack | Forest, direct attack | CNN, direct attack |
|---|---:|---:|---:|---:|
| All features, FGSM | 100% | 99.99% | 57.2% | 83.37% |
| All features, BIM | 100% | 99.99% | 41.3% | 76.42% |
| Top-10 features only | 100% | 100% | 99.2–100% | 97.74–97.94% |

- **The original forest is much weaker than the CNN when all features are attacked:** about 61% against 95%. This is the main argument against Random Forest here.
- After retraining it scores 100% on the replayed attacks, but only 41–57% on the direct attack.

**How to read these tables**
- A forest has no gradients, so FGSM and BIM can't be built on it. They are built on the CNN and replayed on the forest ("copied").
- The forest's "direct" attack is a random search on up to 1,000 rows with 100 tries each. The CNN's is a real gradient attack. The two direct columns are different attacks, so don't rank the models with them.

## Which features matter most

| Rank | SHAP + FPC | LIME + FPC |
|---:|---|---|
| 1 | `frame.encap_type` | `frame.encap_type` |
| 2 | `radiotap.dbm_antsignal` | `radiotap.dbm_antsignal` |
| 3 | `udp.dstport` | `udp.dstport` |
| 4 | `wlan.fcs.bad_checksum` | `wlan.fcs.bad_checksum` |
| 5 | `udp.length` | `radiotap.datarate` |
| 6 | `wlan.rsn.capabilities.mfpc` | `udp.srcport` |
| 7 | `frame.len` | `udp.length` |
| 8 | `radiotap.datarate` | `frame.len` |
| 9 | `arp.proto.type` | `wlan.rsn.capabilities.mfpc` |
| 10 | `frame.time_delta_displayed` | `radiotap.length` |

- SHAP and LIME agree on 8 of the 10 features.
- 6 of the SHAP list are also in the CNN's IG list.
- **FPC is zero for all 25 ranked features.** Replacing any single feature never changed the forest's macro F1. The "dual" ranking is therefore really a SHAP or LIME ranking on this device.
- Identifier and clock columns were left out of this ranking, but the forest still uses them.

## Why Random Forest

- It is a strong, simple baseline for table data, and it does not depend on column order as the CNN does.
- It trains quickly and needs little tuning.
- It averages 100 trees, which reduces overfitting compared with one tree.

## Limits to admit

- One seed only.
- The forest keeps identifier and time columns, like the CNN. For UAV we showed that they inflate the score a lot. We have not tested this for the other devices.
- It was kept because of its test score, with no second round.

Raw results: `ml-discussion/random-forest/results/UAV-UAV1/`
