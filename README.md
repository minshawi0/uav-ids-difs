<div align="center">

# 🛡️ UAV Intrusion Detection · Independent Reproduction

**Reproducing _"Dual-Impact Feature Selection for Adversarially Robust UAV Intrusion Detection"_**
Alsaraireh, Al-Fayoumi & Alnabhan · *Drones* 2026, 10(7), 503 · [doi:10.3390/drones10070503](https://doi.org/10.3390/drones10070503)

![Part A](https://img.shields.io/badge/Part%20A-complete%20(1%20seed)-1a9e77)
![clean CNNs](https://img.shields.io/badge/clean%20CNNs-3%20%2F%203-1a9e77)
![DIFS rankings](https://img.shields.io/badge/DIFS%20rankings-3%20%2F%203-1a9e77)
![robustness](https://img.shields.io/badge/robustness%20cells-36%20%2F%2036%20at%20paper%20settings-1a9e77)
![verified](https://img.shields.io/badge/cells%20verified-74%20%2F%2074-1a9e77)
![PyTorch](https://img.shields.io/badge/PyTorch-CNN--1D-ee4c2c)
![ART](https://img.shields.io/badge/ART-1.20.1-3b6fd8)

</div>

> **The short version.** The paper builds a 1-D CNN intrusion detector for three drone network scenarios, ranks the features that matter most for both accuracy and attacks (DIFS), and shows that adversarial retraining makes the detector robust. We rebuilt every stage from the public UAV-NIDD data, without the authors' code, and compare our numbers with theirs table by table. Clean accuracy matches closely for UAV and AP. With the paper's attack settings, 34 of 36 robustness cells land within 5 points of the paper, and retrained models reach its 99%+ when scored its way. Hardened models are still easy to fool with attacks built against them directly, and GCS retraining is unstable.

> [!IMPORTANT]
> **Joining for Part B or Part C?** Start with the **[team handoff](docs/HANDOFF.md)**. If you use Claude, ChatGPT or another assistant, point it at that file and say *"follow the instructions for the assistant"*. It will ask who you are and set you up.

## Contents

1. [The paper in one picture](#the-paper-in-one-picture)
2. [Where we stand](#where-we-stand)
3. [Headline results](#headline-results)
4. [Repository map](#repository-map)
5. [How to reproduce](#how-to-reproduce)
6. [Rules we follow](#rules-we-follow)
7. [Preprocessing audit (detailed)](#preprocessing-audit-detailed)

## The paper in one picture

```mermaid
flowchart LR
    D["📦 UAV-NIDD data<br/>3 scenarios"] --> P["🧹 Preprocessing<br/>§4.2 · Tables 5–6"]
    P --> C["🧠 Clean CNN-1D<br/>§4.2–5 · Tables 8–11"]
    C --> F["🎯 DIFS feature ranking<br/>MPI × FPC · §4.3 · Figs 9–11"]
    C --> A1["⚔️ Full-input attacks<br/>FGSM · BIM · Tables 12–14"]
    F --> A2["⚔️ DIFS-constrained attacks<br/>top-10 features · Tables 15–17"]
    A1 --> R["🛡️ Adversarial retraining<br/>§4.5"]
    A2 --> R
    R --> S["📊 Assessment<br/>Tables 18–19"]
```

The three scenarios are the paper's **UAV1-IDS (UAV)**, **UAV2-IDS (Access Point)** and **UAV3-IDS (Ground Control Station)**.

## Where we stand

| Phase | Paper | UAV | Access Point | GCS | Read |
|---|---|:---:|:---:|:---:|---|
| 1 · Data audit and preprocessing | §4.2, Tables 5–6 | ✅ | ✅ | ✅ | [preprocessing report](reports/preprocessing_report.md) · [GCS source audit](final-results/01-reproduction/03-gcs/README.md) |
| 2 · Clean CNN | Tables 8–11 | ✅ | ✅ | ✅ | [UAV](final-results/01-reproduction/02-uav/README.md) · [AP](final-results/01-reproduction/01-access-point/README.md) · [GCS](final-results/01-reproduction/03-gcs/README.md) |
| 3 · DIFS ranking (IG and LIME) | §4.3, Figs 9–11 | ✅ | ✅ | ✅ | [independent report](final-results/01-reproduction/independent/README.md) |
| 4 · Robustness, ε = 0.1 (round 1) | Tables 12–17 | ✅ 12/12 | ✅ 12/12 | ✅ 12/12 | [round 1](final-results/01-reproduction/06-robustness/round-1-eps-0.1/README.md) |
| 5 · Robustness, ε = 0.03 (paper settings) | Tables 12–17 | ✅ 12/12 | ✅ 12/12 | ✅ 12/12 | [round 2](final-results/01-reproduction/06-robustness/round-2-eps-0.03/README.md) |
| 6 · Assessment and conclusions | Tables 18–19, §7–8 | ✅ | ✅ | ✅ | [Tables 18–19](final-results/01-reproduction/06-robustness/tables-18-19/README.md) · [conclusions](final-results/01-reproduction/CONCLUSIONS.md) |

✅ done and verified. The paper averages three seeds; one seed is measured and two more are prepared. Parts B (other classifiers) and C (other feature selectors) are starting; see the [team handoff](docs/HANDOFF.md).

## Headline results

**Clean CNNs** (Tables 9–11, our selected checkpoints):

| Scenario | Our accuracy | Paper | Δ | Our macro F1 | Paper | Δ |
|---|---:|---:|---:|---:|---:|---:|
| UAV | 96.28% | 96.00% | 🟢 +0.28 | 85.97% | 86.00% | 🟢 −0.03 |
| Access Point | 95.99% | 96.00% | 🟢 −0.01 | 94.63% | 97.00% | 🟡 −2.37 |
| GCS | 90.33% | 94.00% | 🟡 −3.67 | 67.36% | 62.00% | 🔴 +5.36 |

**Robustness, round 2** (the paper's Table 8 settings: ε = 0.03, 10 retraining epochs):

| Group | Cells | Our score against the paper |
|---|---:|---|
| Full input, original model | 6 | 🟢🟡 within −2.9 to +5.0 points; UAV and AP within 1.1 |
| DIFS-constrained, original model | 12 | 🟢🟡 within −1.1 to +4.6 points |
| Retrained, scored the paper's way (transfer) | 18 | 🟢 99.76–100% against the paper's 93.1–99.99% |
| Retrained, attacked directly (white-box, not in the paper) | 18 | 43.79–97.94%, so hardening is weaker than transfer scores suggest |

🟢 within 2 points · 🟡 within 5 · 🔴 more than 5. [All 36 cells](final-results/01-reproduction/06-robustness/round-2-eps-0.03/README.md) · [Round 1 at ε = 0.1](final-results/01-reproduction/06-robustness/round-1-eps-0.1/README.md) · [Conclusions](final-results/01-reproduction/CONCLUSIONS.md)

> [!TIP]
> **New to the project? Start with the [📄 Part A report (PDF)](final-results/01-reproduction/Part-A-Report.pdf).** Each topic is explained in plain English first, then in technical detail.

## Repository map

```text
final-results/
├── 01-reproduction/            Part A · reproduce the paper
│   ├── 01-access-point/        clean CNN rounds for AP (UAV2-IDS)
│   ├── 02-uav/                 clean CNN rounds for UAV (UAV1-IDS)
│   ├── 03-gcs/                 clean CNN rounds for GCS (UAV3-IDS)
│   ├── 04-difs/                IG-based DIFS rankings per scenario
│   ├── 05-robustness/          archived missing-data experiment (supplementary)
│   ├── 06-robustness/          ⭐ Tables 12–19: adversarial robustness, rounds 1 and 2
│   ├── CONCLUSIONS.md          ⭐ what Part A found, phase by phase
│   ├── Part-A-Report.pdf       ⭐ illustrated report, plain English + technical
│   ├── independent/            independent comparison, Figures 9–11, robustness evidence
│   └── resources/              sources, scripts and verification
├── 02-supervised-learning/     Part B · Omar, Yusuf, Ismail
└── 03-feature-selection/       Part C · Farah, Maryam
docs/                           ⭐ team handoff (start here for Parts B and C), CNN walkthrough, archive
part1/                          Colab training notebooks and saved runs (fetched by the notebooks)
ml-discussion/                  ⭐ Start with OVERVIEW.md: speaking order, CNN, Random Forest, DIFS and attacks explained
scripts/ · tests/ · reports/    preprocessing pipeline and checks
```

## How to reproduce

<details>
<summary><b>Preprocessing, clean CNNs and DIFS rankings</b></summary>

Use Python 3.12 in a virtual environment with curl and unzip installed. Run from the project root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/download_data.sh
bash scripts/reproduce.sh
```

</details>

<details>
<summary><b>Robustness cells (Tables 12–17)</b></summary>

Open [`uav-ids-robustness-v3.ipynb`](final-results/01-reproduction/06-robustness/code/round-2/uav-ids-robustness-v3.ipynb) in Colab with a T4 GPU and choose **Run all**. It needs the private input payload (the three frozen model bundles and DIFS lists), which is shared within the team and not published. All 36 cells take about an hour per seed. [`run-cells.py`](final-results/01-reproduction/06-robustness/code/round-2/run-cells.py) does the same on CPU, and [`verify_cells.py`](final-results/01-reproduction/06-robustness/code/verify_cells.py) checks the results.

</details>

## Rules we follow

- **Independent.** No authors' code or private files. Where the paper is silent, the choice is written down as an assumption.
- **Honest comparison.** Differences from the paper are reported in percentage points, including the unfavourable ones. Nothing is tuned to match a published number.
- **Nothing lost.** Every round, run and negative finding stays in the history. Unmeasured values stay blank.
- **Private stays private.** We publish scores, settings, per-row correctness flags and provenance hashes. Checkpoints, input tensors and adversarial examples are not published.

## Preprocessing audit (detailed)

<details>
<summary>The original project README: data audit decisions, outputs and evaluation scope</summary>

**[Part A · Independent reproduction](final-results/01-reproduction/independent/README.md)** · [Evidence map](final-results/01-reproduction/independent/EVIDENCE.md) · [Combined Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/Paired-DIFS.ipynb)

The [strict audit](docs/archive/REPRODUCTION-AUDIT.md) and its roadmap are historical. The independent comparison uses the selected CNNs and paired DIFS rankings. Supplementary experiments are archived.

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

The wrapper tests the code, audits all three exports, builds and verifies UAV/AP, fits CNNs, ranks features and regenerates the report. The default one epoch per run tests the pipeline on all training rows. Use `EPOCHS=25 bash scripts/reproduce.sh` for a longer experiment with early stopping. Results here do not establish convergence or reproduce the paper's reported scores. Run in a fresh output directory when changing the configuration. The old processed partitions were removed from the tree and remain in the Git history. The scripts only consume newly generated `processed/` data.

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

</details>
