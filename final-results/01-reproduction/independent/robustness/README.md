# Robustness · Tables 12–19

[Open scoring notebook in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/robustness/Robustness-Scores.ipynb) · [Independent report](../README.md) · [Source article](https://www.mdpi.com/2504-446X/10/7/503)

> [!NOTE]
> **Superseded on 19 December 2026 (evening).** All 36 cells are now measured. See [Phase 6 · Adversarial robustness](../../06-robustness/README.md). The status paragraph below is kept as the historical record.

**Status (2026-12-19).** AP four full-input conditions measured under independent assumptions; 32 of 36 remain unmeasured (8 UAV/GCS full-input, 24 DIFS). The AP initial pilot label policy remains unverified and hardened archive scores have been validated. See [comparison.csv](comparison.csv) and [current handoff](../../../../docs/HANDOFF.md). UAV/GCS bundles prepared and verified, but no robustness outcomes measured. A successful scoring run with zero supplied conditions does not complete an experiment.

## What the published numbers support

[Retrained minus initial](published-changes.csv) and [DIFS minus all inputs](published-methods.csv) use the [published values](../tables-12-17.csv), expressed in percentage points. The comparison matches scenario, evaluation family and model state. The paper reports different clean scores across rows, so these descriptive differences do not isolate the causal effect of feature selection.

- Tables 12–14 and 15–17 together show an increase in conditional robust accuracy after retraining in 17 of 18 comparisons. The exception is AP, FGSM, IG + FPC, with a decrease of 5.61 points and a clean accuracy decrease of 24.58 points.
- Comparing the two DIFS variants with their corresponding all-input reference, initial models scored higher in 11 of 12 comparisons. For retrained models, four were higher, three tied at printed precision and five were lower. The six all-input references are each used twice. These are descriptive counts, with no claim of independent trials or statistical significance.
- Table 18 selects seven configurations. The reported grades lack sufficiently defined thresholds for assigning our own checkmarks. Keep each clean score, conditional rate and success rate visible.
- Table 19 discusses five outcomes. Conditional robustness and success-rate values are available for AP full-input only. No matched resource measurements support a speed claim. Remaining clean trade-offs require the corresponding hardened models. Ten ranked features verify the list size only. They cannot establish improved interpretability by themselves.

## What we measured

[Clean-only counts](clean-only.csv) were recomputed from the selected test confusion matrices. UAV uses the original R2 cohort, separate from the duplicate sensitivity calculation. These counts apply only if the same exact checkpoint and complete test cohort are used. A different evaluation subset or a new checkpoint requires its own clean denominator.

| Scenario | Model | Correct clean | Total test |
|---|---|---:|---:|
| AP | R2 | 121,189 | 126,248 |
| UAV | R2 | 163,213 | 169,513 |
| GCS | R4 42a | 67,550 | 74,779 |

A clean matrix cannot show which initially correct observations later changed. AP paired outcomes and hardened checkpoints were subsequently obtained; see the comparison and GPU evidence. Prior random missing-data and attribution results are excluded.

### AP independent full-input results

| Family | Initial conditional robust % | Retrained conditional robust % | Published initial / retrained % |
|---|---:|---:|---:|
| FGSM | 63.6089 | 45.4979 | 95.64 / 99.63 |
| BIM | 55.6420 | 43.3424 | 94.51 / 99.91 |

AP clean accuracy remained approximately 96%. The hardened results do not confirm the published robustness improvement. Earlier initial CPU label policy is unverified; protocol and input-scale equivalence are unresolved. Audit these before expanding the experiment queue, preserve the negative findings, and do not tune to match paper numbers. The FGSM-trained/BIM result is supplementary only. See [BIM evidence](ap-bim-gpu-evidence.json) and [comparison](comparison.csv).

## Scoring authorized evaluation records

The CPU notebook downloads and verifies the three matrices and reference CSV. It exports a ZIP containing both published comparisons, the clean counts, a comparison with missing cells left blank and a [CSV template](paired-template.csv). For existing paired outcomes only, enable use_records in the last cell. Do not include raw traffic, identities or confidential metadata.

Each observation has one row. Use scenario, family, method and state exactly as listed in [the reference](../tables-12-17.csv). Use opaque run_id, model_id, cohort_id, protocol_id and sample_id values. Record clean_correct and evaluated_correct as 0 or 1 for the same labeled observation. Include originally wrong cases too. Do not merge different populations within a run. Review provenance and completeness independently before accepting an output. The scorer cannot establish authorization, authenticity, cohort coverage, matching or functional validity from flags alone.

Following Table 7, the denominator is the number correct on clean inputs in the paired cohort. ASR is the share of those cases that became wrong. The conditional robust percentage is 100 minus ASR in percent. It differs from unconditional evaluated accuracy. Results are reported by run without pooling. Blank values mean unavailable.

## Checks

The [scorer](score.py) and [tests](test_score.py) were checked on CPU. To repeat unit tests, copy the parent tables-12-17.csv to reference.csv in this directory and run `python -m unittest -q test_score`. Fixtures test arithmetic only. The notebook was checked using local copies of the pinned downloads and the ZIP was validated. Live Colab networking and browser download have not been tested.


## AP Round 2 clean records

[Clean flags](AP-clean.json) · [Rebuild and export CSV in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/robustness/AP-clean.ipynb) · [Ordered row IDs](../../01-access-point/round-2/test_rows.npy)

CPU inference with frozen weights reproduced all 121 confusion matrix entries, 121,189 correct and 5,059 incorrect across 126,248 test examples. These are regenerated flags. Aggregate agreement cannot verify historical per-row predictions. For a paired evaluation, use this same model and cohort and check the clean flags before combining records. The subsequent AP experiments are recorded in comparison.csv.

The JSON stores zero-based positions within the ordered test array. Each listed position has clean_correct = 0 and all others have 1. The corresponding value in test_rows.npy gives sample_id. The CSV digest covers the header sample_id,clean_correct and integer rows with LF endings. The reconstruction was verified against the exported digest. The notebook exports clean.csv and manifest.json without training or altering test inputs.

## All three clean cohorts

[Export all clean records in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/independent/robustness/Clean-outcomes.ipynb) · [UAV flags](UAV-clean.json) · [GCS flags](GCS-clean.json)

| Frozen model | Correct | Incorrect | Accuracy | Macro F1 | Matrix cells matching |
|---|---:|---:|---:|---:|---:|
| AP R2 | 121,189 | 5,059 | 95.99% | 94.63% | 121/121 |
| UAV R2 | 163,213 | 6,300 | 96.28% | 85.97% | 169/169 |
| GCS R4 42a A | 67,550 | 7,229 | 90.33% | 67.36% | 100/100 |

CPU inference on the original saved test cohorts reproduced each aggregate matrix. We retained the original UAV cohort and one selected GCS run. The latter does not represent typical performance across seeds. All flags use the AP encoding described above. The export verifies file digests and reconstructs each CSV from its ordered test IDs. No individual historical predictions were available to check row-level equivalence.

For Tables 12–17 these data establish only the clean side for the corresponding original models. An independent paired result requires evaluated outcomes for matching IDs and the same checkpoint under a documented protocol. A different model or subset needs its own clean results. Leave missing measurements blank.
