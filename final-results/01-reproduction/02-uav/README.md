# UAV · UAV1

[UAV DIFS · Both phases](../04-difs/02-uav/README.md)

**Selected result — Round 2.** The 20% test split came closest to Table 9 in both size and scores. Accuracy reached 96.28% and macro F1 reached 85.97%. Both match at the paper’s whole-percent precision. There were 31 extra test rows. Repeatability across training seeds remains untested.

[Three-page report](UAV-Final-Report.pdf) · [Both runs](all-runs.csv) · [Selected implementation and evidence](round-2/README.md)

![Comparison of both runs](overview.png)

## UAV Round 2 · 20% test

[Open UAV Round 2 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/UAV-Round-2.ipynb) · [Notebook](round-2/UAV-Round-2.ipynb)

Round 2 keeps the 594,339 training rows and the Table 8 settings. After filtering duplicates, it moves 42,965 validation rows into testing by class, leaving 83,713 validation rows and 169,513 test rows. That is exactly 20% of the retained rows and 31 more than Table 9. Some test rows helped select the Round 1 checkpoint, so this comparison is exploratory. [Round 2 results](round-2/README.md) reached **96.28% accuracy and 85.97% macro F1**.

## UAV Round 1 · Clean CNN

[Open UAV Round 1 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/UAV-Round-1.ipynb) · [Notebook file](round-1/UAV-Round-1.ipynb)

Use a T4 GPU. Section 3 downloads and checks the UAV data automatically. The 70/15/15 split uses seed 42, 44 inputs including identifiers and 13 classes. All three partitions match the saved data exactly after filtering duplicates. Training starts in section 4 with Table 8 settings. Save the ZIP in section 5.

The test set has 126,548 rows. Table 9 reports 169,482. Round 1 follows the written split. [Round 1 results](round-1/README.md) reached **96.63% accuracy and 95.27% macro F1**.

## Data checks

The source CSV contains 44 inputs plus the label. Removing corrupted rows and testing deduplication variants explained the DoS discrepancy. The default reduced-feature variant yields 3,213 DoS records and 6,350 Normal records. The paper reports 7,923 Normal records. The profile retaining identifiers produces different counts.

[Audit](../resources/reports/column_audit.txt) · [Preliminary counts and one-epoch checks](../resources/reports/preprocessing_report.md) · [Paper, Tables 6 and 9](https://doi.org/10.3390/drones10070503)

