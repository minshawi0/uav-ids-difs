# Ground Control Station · UAV3

**Selected best observed run · [Round 4 · 42a, epoch 8](round-4/42a/A/)**. This checkpoint reached 90.33% accuracy and 67.36% macro F1. We chose it after comparing test results. Report it alongside the stability summary below.

**[Final GCS report](GCS-Final-Report.pdf)** · The three-seed mean was 78.55% accuracy and 65.24% macro F1. Repeating seed 42 gave a 26.74-point gap. The baseline was unstable.

[All four rounds in CSV](all-runs.csv) · [Selected weights](round-4/42a/A/best.pt) · [Class scores](round-4/42a/A/classes.csv) · [Training notebook](round-4/GCS-Round-4.ipynb)

![Four rounds](overview.png)

[Why GCS accuracy fell · Paper comparison and saved-model checks](investigation.md)

## GCS Round 4 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-4.ipynb)

Five fresh trials reuse the Round 2 partitions and Round 3 A settings. Trials 42a and 42b check same-seed repeatability in one runtime. Seeds 43, 44 and 45 provide a separate mean, sample standard deviation and range. The split seed stays 42. Report all runs, including DoS and De-authentication recall. Treat results as exploratory because the test set was reused.

Section 3 checks a cached workbook or retrieves it from Figshare. If retrieval fails, supply the verified GCS-Round-4-inputs.zip privately or put the original workbook in the working directory as GCS.xlsx. Section 4 trains all five models. Section 5 exports one ZIP. [Round 4 results](round-4/README.md) showed a 26.74-point accuracy gap with identical starting weights.

## GCS Round 3 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-3.ipynb)

One run on the verified Round 2 partitions saves three checkpoints. A minimizes weighted validation loss (the baseline), B minimizes ordinary validation loss and C maximizes validation accuracy. The earliest epoch wins ties. Some rules may choose the same epoch. The training objective, scheduler and early stopping still use weighted loss.

Section 4 freezes the three choices before testing. Compare macro F1, accuracy and recall for DoS and De-authentication on validation data. Treat the reused test set as exploratory. Section 5 downloads one ZIP containing all three models and reports. [Verified Round 3 results](round-3/README.md) show 84.50% baseline accuracy and 85.31% for both alternatives.

## GCS Round 2 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-2.ipynb)

Keep the 261,743 Round 1 training rows and Table 8 settings. Move 18,727 validation records to testing while keeping identical inputs together. This leaves 37,369 validation rows and 74,779 test rows (20% rounded up). All ten test class sizes match Table 11 by design. The original paper's exact records remain unknown. The comparison is exploratory because some test rows helped select the Round 1 checkpoint.

[Round 2 results](round-2/README.md) reached 68.40% accuracy and 64.49% macro F1. The test counts match Table 11, but accuracy fell short.

Section 3 downloads the source and checks the split. Training starts in section 4. Save the results ZIP in section 5.

## GCS Round 1 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-1.ipynb)

Use a GPU. Section 3 downloads and verifies the workbook. Section 4 starts training. The written 70/15/15 target yields 261,743 training, 56,096 validation and 56,052 test rows in our check. Table 11 reports 74,779 test rows. All ten classes are present in each split. Equal model inputs stay together across the split. Headers appear misaligned, so the baseline uses 84 positional fields, with A and C treated as addresses. This notebook is specific to the original workbook. The smaller GitHub export remains excluded.


**All 10 class counts match [Table 6](https://doi.org/10.3390/drones10070503).** We identified a matching source and cleaning order. The authors’ exact file and split remain unconfirmed. [Round 1 results](round-1/README.md) were verified at **78.50% accuracy and 64.59% macro F1**.

[Run the source check in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Source-Check.ipynb) · [Notebook](GCS-Source-Check.ipynb) · [Input fields, counts and SHA-256](GCS-source-check.json)

## Which file to use

The original [Figshare deposit](https://doi.org/10.6084/m9.figshare.25486462) includes UAV-NIDD-UAG.zip (file 48745870). Inside it, `UAV-NIDD-UAG/UAV-NIDD/UAV-NDD CSV/GSC Case3 Label .csv` is an Excel workbook despite its name. It has 84 inputs plus Class, 823,632 data rows and 373,891 distinct rows using the raw labels.

The updated Figshare file (56418563) has a combined CSV identical to the [GitHub GCS export](https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset/tree/1d6948882ef9c2a0e4708462614880656c1126bf). Both have 44 inputs, no De-authentication and overlapping Scanning and Reco records. Keep those files out of the paper reproduction.

## Why order matters

Remove duplicate rows using all inputs and the raw label before grouping labels for the count comparison. Trimming Fake Landing first gives 378 distinct records. Keeping the trailing space during deduplication yields 489, as published. This leaves 111 repeated feature-label pairs after trimming. Keep equivalent rows together when splitting and check overlap before reporting any performance. Matching Table 6 alone does not resolve possible column alignment issues or establish Table 11 test membership.
