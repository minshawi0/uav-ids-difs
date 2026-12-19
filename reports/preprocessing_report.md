# UAV-NIDD preprocessing and evaluation

All counts below come from the current local manifests. See the README for audit decisions and limitations.

## Deduplication variants

| Scenario | Class | Labelled | All fields | Without clocks and frame IDs | Parsed default | Paper |
|---|---|---:|---:|---:|---:|---:|
| uav | Brute-Force | 175925 | 175925 | 169872 | 169868 | 175925 |
| uav | DDoS | 193180 | 193180 | 172078 | 172078 | 193171 |
| uav | De-authentication | 14606 | 14606 | 14382 | 14283 | 14606 |
| uav | DoS | 6424 | 6424 | 3213 | 3213 | 3213 |
| uav | Fake Landing | 24050 | 24050 | 16697 | 9292 | 24050 |
| uav | GPS Jamming | 41600 | 41600 | 41600 | 41600 | 41600 |
| uav | ICMP Flooding | 47544 | 47544 | 47544 | 47544 | 47544 |
| uav | MITM | 151586 | 151586 | 96073 | 25155 | 151586 |
| uav | Normal | 17949 | 6358 | 6350 | 6350 | 7923 |
| uav | Reconnaissance | 6 | 6 | 6 | 6 | 6 |
| uav | Replay | 25977 | 25977 | 25876 | 25831 | 25977 |
| uav | Scanning | 9030 | 9030 | 4427 | 3527 | 9030 |
| uav | UDP Flooding | 152775 | 152775 | 152775 | 152775 | 152775 |
| ap | Brute-Force | 172509 | 172509 | 170101 | 170068 | 172509 |
| ap | DDoS | 31612 | 31591 | 10687 | 10498 | 31591 |
| ap | De-authentication | 155564 | 155488 | 16535 | 16416 | 155488 |
| ap | DoS | 23612 | 23612 | 23612 | 23612 | 23612 |
| ap | Evil Twin | 10034 | 10034 | 9961 | 9885 | 10034 |
| ap | Fake Landing | 24584 | 24584 | 23480 | 16438 | 24584 |
| ap | MITM | 5016 | 5016 | 4916 | 4886 | 5016 |
| ap | Normal | 129541 | 129541 | 129268 | 128917 | 129541 |
| ap | Reconnaissance | 40 | 20 | 20 | 20 | 20 |
| ap | Replay | 8525 | 8525 | 5930 | 5748 | 8525 |
| ap | Scanning | 70319 | 70319 | 39596 | 32131 | 70319 |

## Saved splits

The last column is the maximum test accuracy for a deterministic function of the saved features. Train matches with a different label are a separate diagnostic.

| Run | Parsed unique | Conflict rows before split | Train | Val | Test | Removed after transform | Same X+Y in train | Different Y in train | Test ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ap/blocks | 418619 | 2879 | 293031 | 62777 | 62750 | 61 | 0 | 247 (0.394%) | 99.783% |
| ap/keep-ids/blocks | 631239 | 26542 | 441867 | 94686 | 94686 | 0 | 0 | 4161 (4.395%) | 100.000% |
| ap/keep-ids | 631239 | 26542 | 441867 | 94686 | 94686 | 0 | 0 | 2885 (3.047%) | 99.702% |
| ap/seed-43 | 418619 | 2879 | 293031 | 62769 | 62739 | 80 | 0 | 310 (0.494%) | 99.959% |
| ap/seed-44 | 418619 | 2879 | 293031 | 62751 | 62754 | 83 | 0 | 318 (0.507%) | 99.959% |
| ap | 418619 | 2879 | 293031 | 62717 | 62707 | 164 | 0 | 348 (0.555%) | 99.927% |
| uav/blocks | 671522 | 15491 | 470066 | 90456 | 89204 | 21796 | 0 | 1087 (1.219%) | 99.914% |
| uav/keep-ids/blocks | 849061 | 0 | 594339 | 126399 | 126405 | 1918 | 0 | 0 (0.000%) | 100.000% |
| uav/keep-ids | 849061 | 0 | 594339 | 126678 | 126548 | 1496 | 0 | 0 (0.000%) | 100.000% |
| uav/seed-43 | 671522 | 15491 | 470066 | 87382 | 86970 | 27104 | 0 | 1950 (2.242%) | 99.799% |
| uav/seed-44 | 671522 | 15491 | 470066 | 87233 | 86852 | 27371 | 0 | 1906 (2.195%) | 99.766% |
| uav | 671522 | 15491 | 470066 | 86877 | 86250 | 28329 | 0 | 1891 (2.192%) | 99.763% |

## CNN checks

One-epoch runs are integration checks only. Both rows use the same checkpoint. The second excludes test vectors with multiple labels anywhere in the saved data.

| Run | Epochs | Train rows | Evaluation | Support | Accuracy | Macro F1 |
|---|---:|---:|---|---:|---:|---:|
| ap/blocks | 1 | 293031 | all_test | 62750 | 84.626% | 0.5280 |
| ap/blocks | 1 | 293031 | unambiguous_test | 62173 | 85.357% | 0.5378 |
| ap/keep-ids | 1 | 441867 | all_test | 94686 | 96.228% | 0.8829 |
| ap/keep-ids | 1 | 441867 | unambiguous_test | 90605 | 98.389% | 0.8947 |
| ap/seed-43 | 1 | 293031 | all_test | 62739 | 80.763% | 0.5427 |
| ap/seed-43 | 1 | 293031 | unambiguous_test | 62325 | 81.067% | 0.5450 |
| ap/seed-44 | 1 | 293031 | all_test | 62754 | 88.449% | 0.5935 |
| ap/seed-44 | 1 | 293031 | unambiguous_test | 62335 | 88.894% | 0.5987 |
| ap | 1 | 293031 | all_test | 62707 | 86.576% | 0.5966 |
| ap | 1 | 293031 | unambiguous_test | 62225 | 87.025% | 0.5997 |
| uav/blocks | 1 | 470066 | all_test | 89204 | 84.169% | 0.6701 |
| uav/blocks | 1 | 470066 | unambiguous_test | 87736 | 85.489% | 0.6740 |
| uav/keep-ids | 1 | 594339 | all_test | 126548 | 94.583% | 0.7817 |
| uav/keep-ids | 1 | 594339 | unambiguous_test | 126548 | 94.583% | 0.7817 |
| uav/seed-43 | 1 | 470066 | all_test | 86970 | 87.050% | 0.6640 |
| uav/seed-43 | 1 | 470066 | unambiguous_test | 84277 | 89.563% | 0.6713 |
| uav/seed-44 | 1 | 470066 | all_test | 86852 | 85.252% | 0.6519 |
| uav/seed-44 | 1 | 470066 | unambiguous_test | 84165 | 87.740% | 0.6598 |
| uav | 1 | 470066 | all_test | 86250 | 85.636% | 0.6486 |
| uav | 1 | 470066 | unambiguous_test | 83556 | 88.128% | 0.6543 |

## Classes with fewer than 50 parsed rows

Each seed is a separate split and fit. Reusing a tiny pool does not create independent observations.

| Run | Class | Seed | Test support | F1 |
|---|---|---:|---:|---:|
| ap/blocks | Reconnaissance | 42 | 3 | 0.3158 |
| ap/keep-ids | Reconnaissance | 42 | 3 | 0.2222 |
| ap/seed-43 | Reconnaissance | 43 | 3 | 0.0909 |
| ap/seed-44 | Reconnaissance | 44 | 3 | 0.0000 |
| ap | Reconnaissance | 42 | 3 | 0.1875 |
| uav/blocks | Reconnaissance | 42 | 1 | 0.0000 |
| uav/keep-ids | Reconnaissance | 42 | 1 | 0.0000 |
| uav/seed-43 | Reconnaissance | 43 | 1 | 0.0000 |
| uav/seed-44 | Reconnaissance | 44 | 1 | 0.0000 |
| uav | Reconnaissance | 42 | 1 | 0.0000 |

## DIFS diagnostic top tens

No known identifier or encoded feature is allowed. Treat names as export positions pending schema confirmation.

### ap/blocks

`radiotap.length`, `wlan.duration`, `radiotap.channel.freq`, `wlan.fcs.bad_checksum`, `radiotap.present.tsft`, `udp.dstport`, `wlan.fc.moredata`, `radiotap.channel.flags.ofdm`, `udp.srcport`, `radiotap.dbm_antsignal`

### ap

`radiotap.channel.freq`, `wlan.duration`, `radiotap.length`, `wlan.fcs.bad_checksum`, `radiotap.present.tsft`, `radiotap.channel.flags.ofdm`, `udp.dstport`, `radiotap.datarate`, `wlan.fc.retry`, `wlan.fc.moredata`

### uav/blocks

`wlan.rsn.capabilities.mfpc`, `wlan.fixed.capabilities.ess`, `radiotap.channel.freq`, `frame.encap_type`, `radiotap.dbm_antsignal`, `radiotap.datarate`, `udp.dstport`, `wlan.fcs.bad_checksum`, `frame.time_delta_displayed`, `udp.srcport`

### uav

`wlan.rsn.capabilities.mfpc`, `radiotap.channel.flags.ofdm`, `wlan.fixed.capabilities.ess`, `udp.dstport`, `wlan_radio.signal_dbm`, `wlan.fcs.bad_checksum`, `radiotap.length`, `udp.length`, `udp.srcport`, `radiotap.channel.freq`

[Per-class precision, recall, F1 and support](class_metrics.csv)

