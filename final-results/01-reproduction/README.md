# Part A · Reproduce the original paper

**[Current independent comparison and paired Figures 9–11](independent/README.md)** · The earlier audit and roadmap are historical. Original results below are retained for provenance.

[Audit](../../docs/archive/REPRODUCTION-AUDIT.md) · [Roadmap](../../docs/archive/REPRODUCTION-ROADMAP.md) · [Paper](https://doi.org/10.3390/drones10070503)

> [!TIP]
> **Part A is complete for one seed.** Start with the [📄 Part A report (PDF)](Part-A-Report.pdf) or the one-page [conclusions](CONCLUSIONS.md). All 36 robustness cells were measured with the paper's settings in [Phase 6](06-robustness/README.md) ([round 2](06-robustness/round-2-eps-0.03/README.md)); the earlier ε = 0.1 round is kept ([round 1](06-robustness/round-1-eps-0.1/README.md)).

**Reproduction status.** Clean CNN comparisons exist for all scenarios. [UAV](04-difs/02-uav/colab/README.md), [AP](04-difs/01-access-point/phase-2/README.md) and [GCS](04-difs/03-gcs/colab/README.md) rankings verify our IG-based calculations only. Local joint flags are supplementary. The independent report adds global LIME rankings. Robustness comparisons for Tables 12–19 are in [Phase 6](06-robustness/README.md). The 05-robustness directory is a supplementary missing-data experiment and is excluded from the findings.

| Scenario | Evidence | Decision |
|---|---|---|
| [Access Point · UAV2](01-access-point/README.md) | Three rounds, six saved models | Round 2 selected for the clean baseline comparison |
| [UAV · UAV1](02-uav/README.md) | [Round 1](02-uav/round-1/README.md) and [Round 2](02-uav/round-2/README.md) verified | Round 2 selected. It matches both rounded scores with 31 extra test rows |
| [Ground Control Station · UAV3](03-gcs/README.md) | [Round 1](03-gcs/round-1/README.md), [Round 2](03-gcs/round-2/README.md), [Round 3](03-gcs/round-3/README.md) and [Round 4](03-gcs/round-4/README.md) verified | [GCS report](03-gcs/GCS-Final-Report.pdf) · [42a](03-gcs/round-4/42a/A/) selected as best observed after test review. Unstable across repeats. Mean accuracy 78.55% over seeds 43–45. |

[UAV presentation](02-uav/UAV-Final-Report.pdf) · [AP presentation](01-access-point/AP-Final-Report.pdf) · [Source data, code and verification](resources/README.md) · [Project index](../README.md)

## What the reference means

We used the same basic cleaning steps as section 4.2.1, including median and mode imputation, label encoding and standardization. We fitted transforms on training rows. Hex conversion, duplicate removal and the treatment of misplaced values were project decisions. The [authors’ notebook](https://github.com/saleemsar/UAV-ADV/blob/14c772eb488e362e17ce200f5aa26a88c4067649/UAV_Functional.ipynb) contains several variants without the exact published row assignments.

Table 8 specifies a batch of 2,048, a maximum of 20 initial epochs and early-stopping patience of five. We used those settings, with a learning rate of 0.001 and dropout of 0.3. The narrative discusses patience of ten and Figure 8 discusses 25 epochs. The [CNN walkthrough](resources/docs/CNN-EXPLAINED.md) explains our implementation.

## Published phases

| Phase | Paper | Status | Read |
|---|---|---|---|
| 1 · Data and preprocessing | §4.2, Tables 5–7 | ✅ with documented data problems | [preprocessing report](../../reports/preprocessing_report.md) |
| 2 · Clean CNNs | Tables 9–11 | ✅ UAV and AP close; GCS unstable | [UAV](02-uav/README.md) · [AP](01-access-point/README.md) · [GCS](03-gcs/README.md) |
| 3 · Dual-impact feature selection | Figures 9–11 | ✅ IG + FPC and LIME + FPC | [independent report](independent/README.md) |
| 4–5 · Attacks and retraining | Tables 12–17 | ✅ 36 / 36 at ε = 0.03, verified | [Phase 6](06-robustness/README.md) |
| 6 · Summary | Tables 18–19, §7–8 | ✅ no invented checkmarks | [Tables 18–19](06-robustness/tables-18-19/README.md) · [conclusions](CONCLUSIONS.md) |
