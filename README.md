# UAV-NIDD preprocessing and DIFS checks

**[Part A · Independent reproduction](final-results/01-reproduction/independent/README.md)** · [Evidence map](final-results/01-reproduction/independent/EVIDENCE.md) · [Combined Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/Paired-DIFS.ipynb)

The [strict audit](docs/REPRODUCTION-AUDIT.md) and its roadmap are historical. The independent comparison uses the selected CNNs and paired DIFS rankings. Supplementary experiments are archived.

[Selected CNN results for AP, UAV and GCS](final-results/README.md) · [AP DIFS results](final-results/01-reproduction/04-difs/01-access-point/phase-2/README.md)

**[Final results and presentation](final-results/README.md)** · [Selected AP Round 2 implementation](final-results/01-reproduction/01-access-point/round-2/README.md) · [UAV report](final-results/01-reproduction/02-uav/UAV-Final-Report.pdf) · [AP report](final-results/01-reproduction/01-access-point/AP-Final-Report.pdf)

This branch audits the [UAV-NIDD CSV exports](https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset) and checks the UAV and Access Point pipeline against [Alsaraireh et al., Drones 10, 503](https://doi.org/10.3390/drones10070503). The source repository contained preprocessing only. The CNN, DIFS and audit tools here are new implementations.

[Column audit](reports/column_audit.txt) · [Counts, splits, one-epoch metrics and top tens](reports/preprocessing_report.md)

**[GCS source audit](final-results/01-reproduction/03-gcs/README.md)** now covers the original Figshare workbook. The following warning applies to the smaller GitHub export only. The downloaded GCS-Case 3 archive contains 44 input fields, lacks De-authentication and includes Replay. Scanning and Reco each have 50,135 rows and exactly the same 1,152 unique feature vectors. The original Figshare workbook has 85 columns including Class. [GCS Round 1](final-results/01-reproduction/03-gcs/round-1/README.md) and [GCS Round 2](final-results/01-reproduction/03-gcs/round-2/README.md) used that original workbook. [GCS Round 3](final-results/01-reproduction/03-gcs/round-3/README.md) compared three checkpoint rules. [GCS final report](final-results/01-reproduction/03-gcs/GCS-Final-Report.pdf) covers all four rounds.

## Reproduce

Use Python 3.12 in a virtual environment with curl and unzip installed. Run from the project root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/download_data.sh
bash scripts/reproduce.sh
```

The wrapper tests the code, audits all three exports, builds and verifies UAV/AP, fits CNNs, ranks features and regenerates the report. The default one epoch per run tests the pipeline on all training rows. Use `EPOCHS=25 bash scripts/reproduce.sh` for a longer experiment with early stopping. Results here do not establish convergence or reproduce the paper's reported scores. Run in a fresh output directory when changing the configuration. Historical tracked outputs are preserved under `legacy-processed/` on the GitHub branch. The scripts only consume newly generated `processed/` data.

For preprocessing alone, run the following after download.

```bash
python scripts/audit_columns.py uav ap
python scripts/preprocess.py uav ap
python scripts/check_splits.py uav ap
python scripts/report.py
```

## Audit decisions

- All 860,652 labelled UAV and 631,356 AP records have the expected 45 and 51 fields including the label. The UAV reader drops 24,732 unlabelled rows. Bad CSV lines raise errors. The audit checks row widths with a second CSV reader.
- Both IP protocol and TTL fields contain addresses. Only 45.54–54.82% parse as numbers. MAC addresses appear in WLAN sequence positions, and ARP descriptions appear in hardware type. A global shift would corrupt other records. The default excludes these positions, addresses, frame counters and suspected clock fields. Even the nominal epoch column contains small deltas. Numeric parseability alone cannot establish the semantics of the remaining fields. Treat the 25 UAV and 27 AP inputs as export positions until verified against original captures.
- The audit records parse fractions, junk, missing values and columns within five points of 90%. More than 1% missing after parsing flags a candidate indicator. No indicator is added because it may encode export artifacts. The schema audit uses labelled rows without consulting class membership. Only training rows fit medians, categories, modes and StandardScaler.
- Decimal strings, hex and explicit byte/dBm suffixes are parsed conservatively. Hex 0x00 and decimal zero are identical. For an identifier-retaining comparison use `--keep-ids`. This keeps original fields and uses 90% numeric parsing with categorical fallback. Output goes to `processed/<scenario>/keep-ids/`. DIFS refuses these runs. The AP comparison recovers 26,542 cross-label rows. Removing columns changes which packets collapse together, so counts are specific to each feature set.
- Hash the parsed features and canonical label before splitting. Keep one row per pair, including different labels for the same features. The random split shuffles within class at seed 42. The blocks split preserves original order within each class. Both initially allocate approximately 70/15/15. Contiguous ranges are a proxy for capture separation. Sessions may overlap.
- After train-only imputation and standardization, float32 collisions can still cross splits. Earlier splits take priority over later ones. This removes 28,329 UAV rows in the random split and 21,796 in blocks. The report shows the resulting support. This filter changes the test population. No class is dropped. The different-label train match rate describes ambiguity across splits. The test-only accuracy ceiling sums the largest label count at each distinct test vector and divides by test size.
- UAV DoS has 3,211 pairs and two singletons by frame number. Only frame.time_relative and radiotap.channel.flags.cck vary inside pairs. Removing clocks yields 3,213, matching Table 6. Normal falls from 17,949 to 6,358 with all fields and 6,350 with default parsing. Removing more fields cannot reach 7,923. The paper's source version or filtering rule remains unknown. No rows were added to force a match.

## Outputs and checks

Each split directory contains Parquet inputs with integer labels, source row indices, ordered feature and class names, fitted state and stats.json. Statistics include per-stage counts, raw label spellings, version information, maximum absolute z-scores, SHA-256 of the source and each preprocessing artifact except the manifest itself. Model metrics bind the manifest and checkpoint hashes. Verify the raw file, every artifact, train replay, label support, block ordering and pairwise split disjointness with check_splits.py.

```python
from scripts.preproc_lib import Preprocessor
p = Preprocessor.load("processed/uav/preprocessor.joblib")
z = p.transform(raw_df)
values = p.inverse_numeric(z)
```

Only load trusted joblib files. Inversion returns imputed numeric values within float32 precision. It cannot recover missing text or excluded fields. A per-feature budget of 0.03 in standardized space means 0.03 times that feature's fitted training standard deviation in raw units. No generic [0,1] clipping or physical interpretation of shifted fields is assumed.

## Evaluation scope

The three convolution blocks use 64/128/256 filters, kernel 3 with padding, ReLU, batch normalization and max pooling. Dense layers use 512/256 units and dropout 0.3. Training uses inverse-frequency cross-entropy, Adam at 0.001, batches of 512, a validation-loss scheduler and patience 10. A second evaluation of each checkpoint excludes test vectors with conflicting labels anywhere in the saved partitions. The training pool still includes conflicts. Metrics JSON includes every class's support. Random seeds 42, 43 and 44 independently repeat splitting, fitting and evaluation. UAV Reconnaissance contributes only one test example per seed.

DIFS uses absolute Integrated Gradients from standardized zero, a local LIME check on a difficult validation row and per-attack K-means centers fitted on up to 512 training rows per class. Silhouette selects from two to five feasible clusters. FPC measures macro-F1 loss when one validation coordinate is replaced with its own cluster center. The diagnostic uses up to 64 validation rows per class, 16 integration steps and equal weights on min-max normalized MPI and FPC. Test data is reserved for model evaluation. The report checks that every top ten contains ten distinct eligible fields.

The broader workflow in the supplied diagram also includes mRMR, hybrid selection, RF, XGBoost, adversarial retraining and external comparisons. These remain separate research stages outside this preprocessing check.
