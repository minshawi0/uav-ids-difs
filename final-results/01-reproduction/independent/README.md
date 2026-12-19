# Independent reproduction · Part A

[Evidence map](EVIDENCE.md) · [All original files](inventory.csv) · [Combined Colab notebook](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/Paired-DIFS.ipynb) · [Study](https://doi.org/10.3390/drones10070503)

**Finding.** A comparable clean CNN result is supported for UAV at the aggregate level. AP accuracy is close, with a lower macro F1. GCS performance varies substantially between runs. The two feature-ranking methods agree more often on AP and UAV than on GCS. The available evidence does **not** establish that the selected features preserve functionality or that hardening improves robustness.

## 1. Scope and evidence

This independent implementation follows Alsaraireh, Al-Fayoumi and Alnabhan, *Drones* 10(7), 503. We accept different seeds, architectures and feature identities where the comparison still measures the same concept. The older audit remains a historical record. No private implementation or author response is required.

The [inventory](inventory.csv) covers the existing original scenario and DIFS folders. We reused all three selected full-width CNNs, kept prior runs and did no retraining. No missing-data results enter the findings. The current notebook regenerates the paired figures and exports one ZIP. The upstream CNN training notebooks are provided for provenance only.

## 2. Data and clean CNNs · Tables 5–11

The published figures are reference values from [Tables 9–11](https://www.mdpi.com/2504-446X/10/7/503). Differences are local minus published, in percentage points. Our scores use the original selected test sets. Computations use unrounded local values.

| Scenario | Saved checkpoint | Test rows local / paper | Accuracy local / paper | Δ pp | Macro F1 local / paper | Δ pp |
|---|---|---:|---:|---:|---:|---:|
| UAV | [R2](../02-uav/round-2/test.json) | 169,513 / 169,482 | 96.28 / 96.00 | +0.28 | 85.97 / 86.00 | −0.03 |
| AP | [R2](../01-access-point/round-2/test.json) | 126,248 / 126,248 | 95.99 / 96.00 | −0.01 | 94.63 / 97.00 | −2.37 |
| GCS | [R4 42a](../03-gcs/round-4/42a/A/test.json) | 74,779 / 74,779 | 90.33 / 94.00 | −3.67 | 67.36 / 62.00 | +5.36 |

The baseline uses training-fitted preprocessing and weighted CNN classification. The selected splits are approximately 70/10/20. Earlier 15% tests remain available. The paper gives multiple split descriptions. Our comparisons are retrospective, since results informed run selection and some earlier validation rows later entered testing. [Class-level metrics and differences](../../../docs/archive/REPRODUCTION-AUDIT.md#class-by-class-reconciliation) remain available. The one UAV Reconnaissance test example makes macro F1 sensitive to a single decision.

[AP seeds 43–45](../01-access-point/round-3/) averaged 94.13 ± 0.34% accuracy and 89.59 ± 3.45% macro F1. [GCS seeds 43–45](../03-gcs/round-4/) averaged 78.55 ± 2.81% and 65.24 ± 1.68% respectively. These are sample standard deviations. GCS 42a and 42b differed by 26.74 accuracy points with the same seed. Treat 42a as the best observed comparison. No equivalent UAV seed series is claimed.

### Material correction · UAV capture duplication

In the labeled source, the 6,424 DoS records contain 3,211 pairs and two singletons. Within each pair, 42 of 44 predictors match exactly, including frame number. The fields named frame.time_relative and radiotap.channel.flags.cck differ by at most 0.5 and 5.01 × 10⁻⁹ respectively. Their values are consistent with differently rounded capture times. Identifying pairs from the other fields yields 3,213 groups independently of the paper count.

[Saved overlap check](uav/dos-check.json). The old split retained 4,496 / 186 / 246 DoS rows. Prioritizing training, then validation, then test leaves 2,936 / 134 / 143 distinct groups. Four validation rows and eight test rows overlap earlier partitions. Another 48 validation and 95 test rows repeat within their own partition. The test overlap was with training. Exact standardized equality had missed these near duplicates.

**Fixed-model sensitivity check.** All 103 excluded test observations were correct. Removing only those observations from the saved confusion counts leaves 169,410 test rows, 96.28% accuracy and 85.59% macro F1 (−0.38 points). This does not remove training multiplicity or the influence of the original validation data on checkpoint selection. We keep the selected baseline and use distinct DoS groups for the attribution background and validation sample. The corrected UAV IG ranking retained the same ordering and FPC values. [Corrected inputs and scores](uav/) · [Original scores](../04-difs/02-uav/colab/).

Normal has 17,949 source observations and 6,358 distinct full predictor rows. All 6,358 survived. The difference from the published 7,923 is consistent with a different source or deduplication convention. No evidence justifies adding rows. The source also contains apparent header shifts, so packet-field names are export labels unless validated.

### GCS column interpretation

The workbook contains actual IP address dictionaries in positions 1 and 3 and port-like values in 2 and 4. The first four printed headers are unreliable. A simple numeric check supports a shift in the main flow fields. Positions 10 + 11 agree with 12 in 352,478 of 352,482 informative rows. The header-based 11 + 12 = 13 relationship holds in only 7 of 347,459. A separate directional payload check favors 32 + 37 = 42 over 33 + 38 = 43. See [counts](gcs/mapping.csv), [check](gcs/mapping.py) and [training-scale coefficients](gcs/gcs-scale.json).

Inputs were reconstructed from standardized values using the recorded scaler. The check requires both components above 0.01 and a total above 1 to avoid zero identities. Relative tolerance is 0.0001 and absolute tolerance 0.05. The actual GCS model uses positions consistently. This supports retaining its scores. It does not prove a universal one-column fix or exact physical semantics, particularly for sparse classes. Keep GCS positional labels and avoid named-feature or protocol-validity claims.

## 3. Independent feature selection · Figures 9–11

We combined the existing Integrated Gradients (IG) scores and the new global LIME estimates separately with the same within-case FPC scores. We reused AP and GCS files directly. For UAV we recomputed the affected explanation population using the existing saved model and attribution code. We kept the CNN inputs fixed. Ranking ten features does not require training a ten-input CNN.

**Assumptions.** Both branches use the same validation cases within a scenario. For LIME we average absolute local surrogate coefficients for the true class across every sampled row, using 1,024 draws per explanation, seed 42 and the same standardized training background. This global aggregation is our interpretation. IG uses true-class logits and LIME uses probability explanations, so compare normalized ranks rather than absolute attribution scales. Each branch combines min–max normalized importance and FPC with equal weights. The earlier positive-drop intersection is a separate diagnostic. The output is ten ranks per method.

**Exclusions.** Ranking omits identifiers, capture clocks, positional address fields, nonphysical category codes and unreliable or constant fields. These restrictions limit memorization artifacts in interpretation, but do not remove them from the existing CNN. Port and timing fields can still encode capture context. The exact exclusions are [UAV](uav/excluded.csv), [AP](../04-difs/01-access-point/phase-2/excluded.csv) and [GCS](../04-difs/03-gcs/colab/excluded.csv). The counts below reflect the eligible universe, not the number of CNN inputs.

| Case | Eligible / inputs | Sample / validation | Macro F1 sample / validation | Median local R² | Top-ten overlap |
|---|---:|---:|---:|---:|---:|
| [UAV](uav/evidence.json) | 25 / 44 | 769 / 83,661 | 96.48 / 93.91% | 0.197 | 8 / 10 |
| [AP](ap/evidence.json) | 27 / 50 | 642 / 63,124 | 97.57 / 96.39% | 0.088 | 9 / 10 |
| [GCS](gcs/evidence.json) | 76 / 84 | 498 / 37,369 | 73.22 / 66.63% | 0.224 | 3 / 10 |

**Interpretation.** The cap of 64 rows per class covers every class and supports a paired, approximately class-balanced comparison. It does not estimate the natural traffic mix. GCS shows the largest macro F1 gap, 6.59 points. Rare-class support reaches just one in UAV and GCS and two in AP. Sample-based ordering is exploratory. Median local R² is low, so the LIME coefficients are weak approximations. The two methods share FPC, making overlap an imperfect measure of independent agreement.

**What FPC establishes.** The recorded macro F1 decrease relative to the unchanged validation sample quantifies model sensitivity under a class-cluster comparison. This is aligned with the paper's performance-drop proxy. It does not independently demonstrate preserved traffic semantics or successful real-world operation. Zero or negative raw drops can have positive normalized scores. The charts show normalized values. No operational inference follows from the plots.

### Figure 9 · UAV

![Two UAV rankings](uav/figure-9.png)

[IG and FPC](uav/top10.csv) · [LIME and FPC](uav/lime-top10.csv) · [Class support](uav/support.csv)

### Figure 10 · Access Point

![Two AP rankings](ap/figure-10.png)

[IG and FPC](../04-difs/01-access-point/phase-2/top10.csv) · [LIME and FPC](ap/lime-top10.csv) · [Class support](ap/support.csv)

### Figure 11 · Ground Control Station

![Two GCS rankings](gcs/figure-11.png)

[IG and FPC](../04-difs/03-gcs/colab/top10.csv) · [LIME and FPC](gcs/lime-top10.csv) · [Class support](gcs/support.csv)

## 4. Robustness · Tables 12–19

> [!NOTE]
> **Superseded on 19–20 December 2026.** All 36 cells are now measured and verified, with the paper's settings, in [Phase 6](../06-robustness/README.md). The status table below is the earlier record, kept for provenance.

[Robustness comparisons and paired scoring](robustness/README.md) · [Independent results status](robustness/comparison.csv)

[Reference measurements and local evidence status](tables-12-17.csv) · [Original article, §§6.2–7.2](https://www.mdpi.com/2504-446X/10/7/503). All scores in the CSV are percentages. Tables 15–17 were converted from fractions. Empty local cells mean unmeasured. The original clean results cannot fill paired condition-specific clean columns.

| Table | Published evidence | Independent finding |
|---|---|---|
| 12 · UAV | Four all-input conditions | 0/4 paired results |
| 13 · AP | Four all-input conditions | 4/4 independent measured results; initial pilot label policy unverified |
| 14 · GCS | Four all-input conditions | 0/4 paired results |
| 15 · UAV | Eight conditions comparing both methods and model states | 0/8 paired results |
| 16 · AP | Eight conditions with a substantial clean-score regression in one row pair | 0/8 paired results |
| 17 · GCS | Eight conditions with varying clean results | 0/8 paired results |
| 18 | Seven selected configurations graded on three criteria | No locally supported grades. No inferred checkmarks. |
| 19 | Robust accuracy, success rate, efficiency, clean trade-off and interpretability | Ten ranked positions demonstrated. AP full-input paired robustness and post-hardening clean evidence available; no matched timing/memory comparison. Rank length alone cannot establish interpretability. |

Across Tables 12–17 the reported conditional robust percentage and success percentage sum to 100 in each row. Comparing initial and retrained rows, the reported robust percentage increased in 17 of 18 pairs. The AP IG/FGSM pair in Table 16 lost 5.61 robust points and 24.58 clean points. The broad trend has an exception. These are calculations on published numbers only. The four AP independent full-input results do not reproduce the published robustness improvement; protocol equivalence remains unresolved. See [comparison.csv](robustness/comparison.csv) and [current handoff](../../../docs/HANDOFF.md). UAV/GCS verified private cohorts are prepared but their robustness outcomes remain unmeasured. 32 conditions remain.

A valid independent comparison needs linked clean and evaluated outcomes for the same observations, identifiers for the initial and hardened models, and an independently verified protocol. Count newly incorrect cases only among initially correct cases for the paper's conditional metric. Aggregate clean confusion matrices cannot supply that paired numerator. No missing-data or feature-importance result is a substitute.

## 5. Reuse and limitations

[Run the combined notebook in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/Paired-DIFS.ipynb) only to regenerate the calculations. It downloads pinned preprocessing notebooks and weights, verifies hashes, recalculates the affected UAV scores, then exports the three pairs and metrics together. Local checks used saved inputs and CPU. Remote Colab execution has not been verified. The [original reports](EVIDENCE.md) contain training and validation plots. Epoch-level precision, recall and F1 were not recorded completely enough to reconstruct the paper's Figure 8. We have not invented those curves.

**Conclusion.** The data support a partial independent reproduction of clean classification and an exploratory paired DIFS comparison. AP full-input independent results show much lower conditional robustness than reported and do not support a claim of independently reproduced adversarial robustness.
