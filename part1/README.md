# Part 1 · Clean CNN baseline

**[Current independent comparison and paired Figures 9–11](../final-results/01-reproduction/independent/README.md)** · The earlier audit and roadmap are historical. Original results below are retained for provenance.

[Audit](../docs/archive/REPRODUCTION-AUDIT.md) · [Roadmap](../docs/archive/REPRODUCTION-ROADMAP.md)

These are historical comparisons. DIFS verification means local consistency only. Supplementary runs remain outside the paper reproduction.

[Verified GCS DIFS results](../final-results/01-reproduction/04-difs/03-gcs/colab/README.md) · [GCS DIFS · Run both phases in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/03-gcs/GCS-DIFS.ipynb)

[Verified UAV DIFS results](../final-results/01-reproduction/04-difs/02-uav/colab/README.md) using the Round 2 checkpoint.

[UAV DIFS · Run both phases in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb)

## GCS Round 4 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-4.ipynb)

Five fresh trials reuse the Round 2 partitions and Round 3 A settings. Trials 42a and 42b check same-seed repeatability in one runtime. Seeds 43, 44 and 45 provide a separate mean, sample standard deviation and range. The split seed stays 42. Report all runs, including DoS and De-authentication recall. Treat results as exploratory because the test set was reused.

Section 3 checks a cached workbook or retrieves it from Figshare. If retrieval fails, supply the verified GCS-Round-4-inputs.zip privately or put the original workbook in the working directory as GCS.xlsx. Section 4 trains all five models. Section 5 exports one ZIP. [Round 4 results](../final-results/01-reproduction/03-gcs/round-4/README.md) showed a 26.74-point accuracy gap with identical starting weights.

## GCS Round 3 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-3.ipynb)

One run on the verified Round 2 partitions saves three checkpoints. A minimizes weighted validation loss (the baseline), B minimizes ordinary validation loss and C maximizes validation accuracy. The earliest epoch wins ties. Some rules may choose the same epoch. The training objective, scheduler and early stopping still use weighted loss.

Section 4 freezes the three choices before testing. Compare macro F1, accuracy and recall for DoS and De-authentication on validation data. Treat the reused test set as exploratory. Section 5 downloads one ZIP containing all three models and reports. [Verified Round 3 results](../final-results/01-reproduction/03-gcs/round-3/README.md) show 84.50% baseline accuracy and 85.31% for both alternatives.

## GCS Round 2 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-2.ipynb)

Keep the 261,743 Round 1 training rows and Table 8 settings. Move 18,727 validation records to testing while keeping identical inputs together. This leaves 37,369 validation rows and 74,779 test rows (20% rounded up). All ten test class sizes match Table 11 by design. The original paper's exact records remain unknown. The comparison is exploratory because some test rows helped select the Round 1 checkpoint.

[Round 2 results](../final-results/01-reproduction/03-gcs/round-2/README.md) reached 68.40% accuracy and 64.49% macro F1. The test counts match Table 11, but accuracy fell short.

Section 3 downloads the source and checks the split. Training starts in section 4. Save the results ZIP in section 5.

## GCS Round 1 · [Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/GCS-Round-1.ipynb)

[Verified GCS Round 1 results](../final-results/01-reproduction/03-gcs/round-1/README.md)

Use a GPU. Section 3 downloads and verifies the workbook. Section 4 starts training. The written 70/15/15 target yields 261,743 training, 56,096 validation and 56,052 test rows in our check. Table 11 reports 74,779 test rows. All ten classes are present in each split. Equal model inputs stay together across the split. Headers appear misaligned, so the baseline uses 84 positional fields, with A and C treated as addresses. This notebook is specific to the original workbook. The smaller GitHub export remains excluded.


## UAV Round 2 · 20% test

[Open UAV Round 2 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/UAV-Round-2.ipynb) · [Notebook](UAV-Round-2.ipynb)

Round 2 keeps the 594,339 training rows and the Table 8 settings. After filtering duplicates, it moves 42,965 validation rows into testing by class, leaving 83,713 validation rows and 169,513 test rows. That is approximately 20% of the retained rows and 31 more than Table 9. Some test rows helped select the Round 1 checkpoint, so this comparison is exploratory. [Round 2 results](../final-results/01-reproduction/02-uav/round-2/README.md) reached **96.28% accuracy and 85.97% macro F1**.

## UAV Round 1 · Clean CNN

[Open UAV Round 1 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/UAV-Round-1.ipynb) · [Notebook file](UAV-Round-1.ipynb)

Use a T4 GPU. Section 3 downloads and checks the UAV data automatically. The 70/15/15 split uses seed 42, 44 inputs including identifiers and 13 classes. All three partitions match the saved data exactly after filtering duplicates. Training starts in section 4 with Table 8 settings. Save the ZIP in section 5.

The test set has 126,548 rows. Table 9 reports 169,482. Round 1 follows the written split. [Round 1 results](../final-results/01-reproduction/02-uav/round-1/README.md) reached **96.63% accuracy and 95.27% macro F1**.

## AP Round 3 · Repeatability

[Open AP Round 3 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/AP-Round-3.ipynb) · [Notebook file](AP-Round-3.ipynb)

Use a GPU runtime. The notebook downloads AP data, verifies the exact Round 2 train, validation and test row indices, then trains three fresh CNNs using seeds 43, 44 and 45. Split seed 42 and the Table 8 settings stay fixed. Download one ZIP from section 5. Report all three scores, their mean and spread. Keep Round 2 separate. This checks training stability on one split. It does not establish the authors’ row assignments or complete the DIFS and robustness stages.

## AP Round 2 · 20% test

[Open AP Round 2 in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/AP-Round-2.ipynb) · [Notebook file](AP-Round-2.ipynb)

This separate notebook downloads the original AP CSV archive and verifies the CSV hash. No prior ZIP is required. Use a fresh runtime. It draws the 20% stratified test set first, then divides the remaining records into training and validation. Seed 42 and Table 8 settings are unchanged. The row assignments change, so this tests sensitivity to the split. It cannot confirm which records the authors used.

| Training | Validation | Test |
|---:|---:|---:|
| 441,867 (70%) | 63,124 (10%) | 126,248 (20%) |

## Round 1 · 15% test

[Open Part1.ipynb in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/part1/Part1.ipynb) · [Original study](https://doi.org/10.3390/drones10070503)

Use a browser and a Google account. If GitHub access is restricted, download Part1.ipynb from this folder and use File → Upload notebook in Colab. Get the unchanged UAV-NIDD-verified.zip from the project owner. Do not unzip it. A GPU is optional. Select Runtime → Change runtime type and choose a GPU if available.

1. Start with **ap / keep-ids / table8**. Run the cells in order and upload the data ZIP at step 2.
2. Record the training, validation and test counts. Expect 441,867 / 94,686 / 94,686 for AP or 594,339 / 126,678 / 126,548 for UAV on this profile.
3. Save the output ZIP before ending your session. The notebook shows two charts and prints the comparison. Check classes.csv for rare classes and confusion.csv for errors. Rows represent true labels.
4. For AP Round 2, switch to the separate notebook above.
5. Leave the reduced feature set and UAV runs for later.

## Decisions to keep in the research log

Table 8 lists 20 initial epochs, batch size 2,048 and patience 5. The training narrative mentions patience 10 and Figure 8 describes 25 epochs. We chose the table for the primary run. The old 25-epoch wrapper in the repository root is a separate experiment. The clean comparison uses the archived stratified partitions from the stated 70/15/15 procedure, including the post-transform overlap filter. Tables 9 and 10 report support closer to 20% of the Table 6 totals. Do not change splits to match a score. Ask the authors which split, training settings and GCS archive they used.

The source inputs remain unchanged. A new run checks the file hashes and split overlap before training. It keeps the best checkpoint by validation loss and evaluates it on the test set. The prior one-epoch figures come from the matching saved manifest. The model uses the existing implementation's kernel size 3, padding 1, inverse-frequency loss, Adam and validation scheduler. These choices and preprocessing differences prevent a claim of exact reproduction. The test sets were already inspected during development. Keep further tuning on validation data and reserve an independent capture for any new generalization claim.

## Team checklist

- [x] [AP Round 3 · Three repeats verified](runs/ap-round3-b5de5048/README.md) — mean accuracy 94.13%, macro F1 89.59%. Clean CNN baseline closed as a partial reproduction. [One-page report](runs/ap-round3-b5de5048/AP-Baseline-Rounds-1-3.pdf)

- [x] Verify the AP and UAV inputs against the original manifests.
- [x] Preserve earlier one-epoch results and record published support and macro F1.
- [x] Test the new batch size on AP and UAV for one epoch.
- [x] [Experiment 1 · AP Table 8 with identifiers retained](runs/ap-keep-ids-table8-35be786e/README.md) — 96.85% accuracy and 0.9699 macro F1. Verified on 94,686 test rows.
- [x] [Round 1 summary for presentation](runs/ap-keep-ids-table8-35be786e/AP-Round-1.pdf)
- [x] AP Round 2 · Prepare and verify the 20% test split and refit preprocessing.
- [x] [AP Round 2 · Colab results](runs/ap-round2-table8-80dc3476/README.md) — 95.99% accuracy and 94.63% macro F1. [One-page comparison](runs/ap-round2-table8-80dc3476/AP-Round-2.pdf)
- [x] [UAV Round 2 verified](../final-results/01-reproduction/02-uav/round-2/README.md) with identifiers retained.
- [x] [GCS Rounds 1–4 verified](../final-results/01-reproduction/03-gcs/README.md).
- [x] [AP combined ranking verified](../final-results/01-reproduction/04-difs/01-access-point/phase-2/README.md).
- [x] [AP model importance and local checks](../final-results/01-reproduction/04-difs/01-access-point/README.md).
- [ ] Save the matching audited runs and compare per-class support and macro F1.
- [ ] Resolve the discrepancies in settings, splits, shifted fields and GCS source.
- [x] Verify the arithmetic of the three local IG-based rankings.
- [x] Compare independent IG and LIME rankings on the same within-case samples.
- [ ] Complete the paper’s adversarial evaluation separately from random missing-data checks.

## Local alternative

Use Python 3.12 and install requirements.txt from the repository root. The notebook and CLI use the same training code. The command below reads the archive directly. Without --data, it reads an existing processed/ directory.

```bash
python part1/baseline.py --data UAV-NIDD-verified.zip --scenario ap --profile keep-ids --preset table8 --out runs/ap-table8
python part1/baseline.py --data UAV-NIDD-verified.zip --scenario uav --profile keep-ids --preset table8 --out runs/uav-table8
```

Use a fresh output path for each run. The **check** preset tests one full epoch at batch 2,048. The **previous** preset uses one epoch at batch 512. Only the **table8** preset runs the primary schedule. The output includes settings, checkpoint, validation history, comparison, confusion matrix, class metrics and verification results. Save these in your team's shared research folder. Do not commit checkpoints or raw data.

## First CPU checks

Both use seed 42 and keep-ids. Each run used all training rows for one epoch. The earlier batch size was 512 and the new one is 2,048. The same test cases were used within each scenario. [Comparison CSV](comparison.csv)

| Scenario | Test rows | Previous accuracy | New accuracy | Previous macro F1 | New macro F1 |
|---|---:|---:|---:|---:|---:|
| AP | 94,686 | 96.23% | 96.38% | 0.8829 | 0.9468 |
| UAV | 126,548 | 94.58% | 95.81% | 0.7817 | 0.8267 |

The AP test contains three Reconnaissance examples. UAV has one, which the model missed. Repeat training before interpreting differences. The AP check ran through the notebook cells in local IPython, and UAV through the Python runner. Colab hosting and GPU execution were not tested.
