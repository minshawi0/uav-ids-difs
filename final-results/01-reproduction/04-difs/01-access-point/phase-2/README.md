# AP Phase 2 · Verified combined ranking

**Five features passed both checks** on the 642-row validation sample. They ranked among the ten highest model-importance scores and showed a positive drop in macro F1 inside the impact top ten. The strongest was the Wi-Fi More Data flag. Its individual check reduced sample macro F1 from 97.57% to 92.31%, a 5.26 percentage-point change.

| Combined rank | Feature | Macro F1 drop in percentage points |
|---:|---|---:|
| 1 | wlan.fc.moredata | 5.26 |
| 2 | wlan.fcs.bad_checksum | 0.28 |
| 4 | radiotap.length | 0.42 |
| 5 | radiotap.present.tsft | 0.56 |
| 8 | radiotap.channel.flags.ofdm | 0.28 |

![Combined ranking](ranking.png)

## Why there are five rather than ten

Of 27 eligible features, five showed a drop, 17 showed no change and five showed an increase. The combined score averages two min-max normalized measures, so a high importance score can put a feature in the top ten even with zero or negative raw impact. The stricter flag requires positive impact and excludes ties crossing tenth place. The scores are relative measures, not probabilities.

## Verification and limitations

All six CSVs matched the reference run byte for byte. We checked the Round 2 checkpoint digest, sample IDs, exclusions, raw macro F1 differences, equal-weight scores and ordering. The 23 excluded inputs remained in the CNN but outside the ranking.

This is an adaptation of [equations 7 and 8](https://doi.org/10.3390/drones10070503). We used validation data, equal weights and a training-only search over two to five clusters. Only two Reconnaissance examples were available in validation. The 97.57% baseline is for this sample. It is neither a new test result nor evidence that a five-feature model would achieve the same score. No CNN was retrained.

[Notebook](../AP-DIFS-2.ipynb) · [Full ranking](ranking.csv) · [Top ten](top10.csv) · [Cluster checks](clusters.csv) · [Sample](sample.csv) · [Exclusions](excluded.csv) · [Phase 1 scores](mpi.csv) · [Run settings](checks.json)

Source archive SHA-256: `1526e08a6c71c80bd1e435fb86d80895c6f79d7ba30a1b215619bbe64ba1bd17`.
