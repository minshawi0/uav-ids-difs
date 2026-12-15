# UAV-IDS graduation project: DIFS reproduction

Goal: reproduce **"Dual-Impact Feature Selection for Adversarially Robust, Functionality-Preserving UAV Intrusion Detection"**
(Alsaraireh, Al-Fayoumi, Alnabhan; *Drones* 2026, 10, 503) on the **UAV-NIDD** dataset
([repo](https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset), [paper](https://doi.org/10.1109/TNSE.2025.3553442)).

**Status: step 1 of 5 is done (preprocessing). The CNN has NOT been started.**

| # | Step | Status |
|---|------|--------|
| 1 | Preprocessing (paper Sec. 4.2.1) | **done, this repo** |
| 2 | Baseline 1D-CNN, one model per scenario | not started (waiting for go-ahead) |
| 3 | DIFS: MPI (Integrated Gradients + LIME) and FPC (K-means), top-10 features | not started |
| 4 | Constrained FGSM / BIM attacks on those features | not started |
| 5 | Adversarial retraining and evaluation (ASR, robust accuracy) | not started |

## What preprocessing means here

A model can only learn from clean numbers. The raw CSVs contain missing cells, text, and columns on very different scales.
The paper uses three steps, then a split. We did the same:

1. **Cleaning**: fill missing numeric cells with the column **median**, missing text cells with the most common value (**mode**).
2. **Categorical encoding**: turn text columns into numbers with **label encoding** (each distinct text value gets an integer).
3. **Scaling**: **StandardScaler** (subtract the mean, divide by the standard deviation, per column).
4. **Split**: **stratified 70 / 15 / 15** into train / validation / test, so every attack class has the same share in each part.

Everything is done separately for the three scenarios (UAV, Access Point, GCS), because they have different features, so there are three models later.

## Where we did NOT follow the paper literally (and why)

| Change | Why |
|---|---|
| Rows with an empty label are dropped (24,732 rows, UAV file only) | The tail of the UAV CSV is corrupted: no label and about one filled cell per row. Nothing to learn from. |
| Exact duplicate rows are dropped before splitting | The paper never lists this, but its Table 6 counts for the Access Point file match **exactly** only after removing duplicates (e.g. Reconnaissance 20, DDoS 31,591). It also stops identical rows from landing in both train and test. |
| Label names unified (`Reco`, `Reconnassiance`, `Ewil Twin`, `Reply`/`replay`, `Bruteforce`...) | The three CSVs spell the same class differently. |
| A text column is read **as numeric** if at least 90 % of its values parse as numbers (hex like `0x0000` included); otherwise it is label-encoded | The CSV cells are shifted and garbled (see below). Label-encoding a mostly numeric column such as `frame.number` would destroy its meaning. |
| Imputer, encoder and scaler are **fitted on train only**, then applied to val and test | Standard practice; avoids test data influencing the scaling. The effect is tiny but it is the correct way. |
| +/- infinity is turned into NaN before imputing | Safety; none were found in the end. |
| Label-encoded columns are also standardized | The paper standardizes "all numerical features" after encoding; the CNN gets one uniform vector. |

Seed is 42 everywhere.

## Things we found in the data (important for later steps)

- **The GCS file in the public repo is not the paper's GCS data.** The paper says 85 features and 206,681 DoS rows;
  the public file has 44 features, 149,434 rows, and after removing duplicates only **36,806** rows (75 % were duplicates).
  The "updated" GCS file on figshare is byte-identical. The 85-feature version may be inside the 1.8 GB `UAV-NIDD-UAG.zip` on
  figshare (not downloaded). Ask the supervisor / check before trusting GCS results.
  Also: `Scanning` and `Reconnaissance` have exactly the same number of rows (50,135) in that file.
- **Columns are misaligned in the Wireshark exports.** In the UAV and AP files `ip.ttl` and `ip.proto` contain **IP addresses**
  in roughly half the rows, `wlan.seq` contains **MAC addresses**, and several `http.*` / `dns` columns hold values from neighbouring columns.
  `ip.ttl` is one of the paper's own example features, so this matters for DIFS.
  These columns are label-encoded as the paper says, but the codes are not meaningful numbers.
- **The UAV file contains raw binary bytes** (read with Latin-1 as fallback).
- **Class counts vs the paper**: AP matches Table 6 exactly. UAV matches except DoS (6,424 here vs 3,213), DDoS (+9) and Normal (6,358 vs 7,923).
- **Tiny classes**: UAV Reconnaissance has 6 rows (4 / 1 / 1 after the split); AP Reconnaissance 20; GCS Evil Twin 10. Per-class metrics for these will be noisy.
- **Heavy-tailed features**: after StandardScaler a few values reach |z| in the hundreds or more. The paper's attack budget epsilon = 0.03 and its "[0,1] input" assumption do not fit StandardScaler; decide this before step 4.
- **Same packets, different labels (label conflicts).** After parsing, some rows have identical features but different labels:
  - Access Point: **13,271 DDoS rows are the same packets as 13,271 De-authentication rows** (26,542 rows, 4.2 % of the file). In the raw CSV they differ only in how
    one field is written: `wlan.fc.moredata` is `0` in every De-auth row and `0x00` in the DDoS rows. Both are the number 0. A model cannot separate these
    rows from features alone, so this caps DDoS/De-auth accuracy. (A pipeline that label-encodes that column as text would "separate" them through the
    notation only, which is a data-collection artifact, not attack behaviour. Parsing hex as numbers removes that shortcut.) This may also explain the paper's low DDoS precision (0.57) on the AP data.
  - GCS: **Scanning and Reconnaissance** share 853 identical feature vectors (plus 296 that also appear as Normal): the same flows labeled twice. 7.2 % of rows conflict.
  - UAV: no conflicts.
  We kept these rows (the paper does not remove them) and measured them so the later per-class results can be explained. Removing them is an option for an extra experiment.
- **Random row-level split.** The paper's split is random per row, so rows from the same capture session sit in both train and test and scores come out optimistic.
  We copy the paper first; a split by capture session is a possible extra experiment.

## Results of preprocessing

Full per-class table (CSV rows, after dedup, paper Table 6, train / val / test): **[reports/preprocessing_report.md](reports/preprocessing_report.md)**

| Scenario | CSV rows | Used rows | Features | Train / Val / Test |
|---|--:|--:|--:|---|
| UAV | 885,384 | 849,061 | 44 | 594,342 / 127,359 / 127,360 |
| Access Point | 631,356 | 631,239 | 50 | 441,867 / 94,686 / 94,686 |
| GCS | 149,434 | 36,806 | 44 | 25,764 / 5,521 / 5,521 |

(The paper counts 45 / 51 / 85 columns, which includes the label column; the UAV and AP CSVs have 44 and 50 feature columns plus the label.)

## Repo layout

```
scripts/download_data.sh   downloads and unzips the 3 CSV archives into data/extracted/ (data is not stored in git)
scripts/preprocess.py      the whole pipeline; writes processed/ and reports/
processed/<uav|ap|gcs>/    train.parquet, val.parquet, test.parquet (features as float32 + `label` int),
                           preprocessor.joblib (medians, modes, encoders, scaler: needed to apply the same
                           transform to adversarial samples later), label_classes.json, feature_names.json, stats.json
reports/preprocessing_report.md   per-class counts and split sizes (auto-generated)
```

## Reproduce

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
bash scripts/download_data.sh
.venv/bin/python scripts/preprocess.py          # about 1 minute
```

Reading a split: `pd.read_parquet("processed/uav/train.parquet")`; the `label` column is an integer index into `label_classes.json`.
To turn new raw rows into model input, load `preprocessor.joblib` (a dict: column types, medians, modes, encoders, fitted `StandardScaler`).

## Next step

When told to continue: build the 1D-CNN from paper Sec. 4.2.2 (Conv 64/128/256, Dense 512/256, dropout 0.3, weighted cross-entropy, Adam 1e-3, early stopping)
and train one per scenario. This machine has no GPU, so train on Kaggle (free GPU). Before that, settle the GCS-data question above.
