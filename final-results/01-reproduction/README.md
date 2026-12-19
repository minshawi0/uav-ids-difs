# Part A · Reproduce the original paper

We completed all three scenarios for the clean CNN baseline from [Alsaraireh, Al-Fayoumi and Alnabhan, Drones 2026, 10, 503](https://doi.org/10.3390/drones10070503). The original work also covers dual-impact feature selection (DIFS) and robustness. [AP model importance and LIME checks](04-difs/01-access-point/README.md) are complete. [AP Phase 2](04-difs/01-access-point/phase-2/README.md) is verified. Five features passed both checks. [UAV DIFS](04-difs/02-uav/colab/README.md) verified both phases. Three features passed both checks. [GCS DIFS](04-difs/03-gcs/colab/README.md) verified both phases. Four fields passed both checks. Rankings are complete for all three scenarios. [AP random missing-data check](05-robustness/01-access-point/colab/README.md) is verified. [UAV missing-data check](05-robustness/02-uav/README.md) is ready for Colab. The paper’s adversarial evaluation remains open.

| Scenario | Evidence | Decision |
|---|---|---|
| [Access Point · UAV2](01-access-point/README.md) | Three rounds, six saved models | Round 2 selected for the clean baseline comparison |
| [UAV · UAV1](02-uav/README.md) | [Round 1](02-uav/round-1/README.md) and [Round 2](02-uav/round-2/README.md) verified | Round 2 selected. It matches both rounded scores with 31 extra test rows |
| [Ground Control Station · UAV3](03-gcs/README.md) | [Round 1](03-gcs/round-1/README.md), [Round 2](03-gcs/round-2/README.md), [Round 3](03-gcs/round-3/README.md) and [Round 4](03-gcs/round-4/README.md) verified | [GCS report](03-gcs/GCS-Final-Report.pdf) · [42a](03-gcs/round-4/42a/A/) selected as best observed after test review. Unstable across repeats. Mean accuracy 78.55% over seeds 43–45. |

[UAV presentation](02-uav/UAV-Final-Report.pdf) · [AP presentation](01-access-point/AP-Final-Report.pdf) · [Source data, code and verification](resources/README.md) · [Project index](../README.md)

## What the reference means

We used the same basic cleaning steps as section 4.2.1, including median and mode imputation, label encoding and standardization. We fitted transforms on training rows. Hex conversion, duplicate removal and the treatment of misplaced values were project decisions. The authors’ exact row assignments and implementation are unavailable.

Table 8 specifies a batch of 2,048, a maximum of 20 initial epochs and early-stopping patience of five. We used those settings, with a learning rate of 0.001 and dropout of 0.3. The narrative discusses patience of ten and Figure 8 discusses 25 epochs. The [CNN walkthrough](resources/docs/CNN-EXPLAINED.md) explains our implementation.

## From the dataset to the final comparison

```mermaid
flowchart TD
    A["UAV-NIDD data audit"] --> B["AP and UAV preprocessing"]
    A --> C["GCS Rounds 1–4 verified"]
    B --> D["AP clean CNN baseline"]
    B --> E["UAV Rounds 1 and 2 verified"]
    D --> F["Round 1 · 15% test"]
    D --> G["Round 2 · 20% test"]
    G --> H["Round 3 · repeat training"]
    F --> I["AP comparison"]
    G --> I
    H --> I
    I --> J["AP combined ranking verified"]
    J --> K["GCS ranking verified · AP missing-data check verified"]
```
