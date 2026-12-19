# UAV DIFS · Colab verification

**All 25 features ranked in the same order as our reference run.** Three ranked in the top ten for both model importance and performance impact and showed a positive drop in macro F1.

| Overall rank | Feature | Combined score | Macro F1 drop in percentage points |
|---:|---|---:|---:|
| 1 | Channel frequency (`radiotap.channel.freq`) | 0.7040 | 0.1208 |
| 3 | Wi-Fi ESS flag (`wlan.fixed.capabilities.ess`) | 0.6334 | 0.2429 |
| 4 | Frame length (`frame.len`) | 0.5042 | 0.1219 |

Frame encapsulation type ranked second overall because the model gave it high importance. Changing it left macro F1 unchanged, so it missed the joint criterion.

![UAV combined ranking](ranking.png)

## What we measured

The [combined notebook](../UAV-DIFS.ipynb) reused the [Round 2 CNN](../../../02-uav/round-2/README.md). The checkpoint, split indices, feature order and labels matched. Accuracy was 96.33% on all 83,713 validation rows. Both phases used the same [769 distinct validation rows](sample.csv) across 13 classes, up to 64 per class with just one Reconnaissance example. Baseline macro F1 on this sample was 96.48%. The single example limits conclusions about that class.

1. We measured [model importance](mpi.csv) using 256-step Integrated Gradients. The CNN retained 44 inputs. We [excluded 19 fields](excluded.csv) from ranking. [View the importance chart](mpi.png).
2. We used [clusters fitted on training data](clusters.csv) to change one field at a time, leaving normal rows unchanged. Macro F1 fell for three features, stayed unchanged for 20 and rose for two. We averaged normalized importance and impact with equal weights. See the [full ranking](ranking.csv) and [top ten](top10.csv).

## Verification and limits

The [comparison](comparison.csv) shows identical performance impacts and a maximum absolute combined score difference below 0.000001. The sample, exclusions and clusters matched. This verifies repeatability of our validation analysis. We did not retrain the CNN, evaluate a three-feature model or establish an exact match with the paper.

The [local LIME explanations](lime.csv) used the same example for 12 of 13 classes. For DDoS, Colab selected row 671086 and the reference selected 677209. The saved model assigned both nearly 100% DDoS probability. The cause of the selection difference is uncertain. All local Colab fits had R² below 0.44, so these explanations provide weak evidence. LIME does not enter the ranking. See the [per-class comparison](local-comparison.csv).

[Run settings, versions and hashes](checks.json) · CPU run, seed 42. The two comparison CSVs supplement the original Colab outputs.

UAV-DIFS.zip SHA-256 `0906a07f02f48534e317f5ff69c7bd18f0a99ab93f89f59a04215fbb81745de7`
