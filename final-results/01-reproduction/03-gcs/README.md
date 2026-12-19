# Ground Control Station · UAV3

**All 10 class counts match [Table 6](https://doi.org/10.3390/drones10070503).** We identified a matching source and cleaning order. The authors’ exact file and split remain unconfirmed. No model has been trained.

[Run the source check in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Source-Check.ipynb) · [Notebook](GCS-Source-Check.ipynb) · [Input fields, counts and SHA-256](GCS-source-check.json)

## Which file to use

The original [Figshare deposit](https://doi.org/10.6084/m9.figshare.25486462) includes UAV-NIDD-UAG.zip (file 48745870). Inside it, `UAV-NIDD-UAG/UAV-NIDD/UAV-NDD CSV/GSC Case3 Label .csv` is an Excel workbook despite its name. It has 84 inputs plus Class, 823,632 data rows and 373,891 distinct rows using the raw labels.

The updated Figshare file (56418563) has a combined CSV identical to the [GitHub GCS export](https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset/tree/1d6948882ef9c2a0e4708462614880656c1126bf). Both have 44 inputs, no De-authentication and overlapping Scanning and Reco records. Keep those files out of the paper reproduction.

## Why order matters

Remove duplicate rows using all inputs and the raw label before grouping labels for the count comparison. Trimming Fake Landing first gives 378 distinct records. Keeping the trailing space during deduplication yields 489, as published. This leaves 111 repeated feature-label pairs after trimming. Keep equivalent rows together when splitting and check overlap before reporting any performance. Matching Table 6 alone does not resolve possible column alignment issues or establish Table 11 test membership.
