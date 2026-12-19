# GCS DIFS · Colab results

**All 76 fields ranked in the same order in Colab and the local reference run.** Four fields ranked in the top ten on both measures and showed a drop in macro F1. The source headers appear shifted, so we identify fields by their positions in the workbook.

| Rank | Field | Combined score | Macro F1 drop in percentage points |
|---:|---|---:|---:|
| 1 | field_81 | 0.9282 | 0.5522 |
| 2 | field_11 | 0.8379 | 0.2475 |
| 3 | field_10 | 0.7541 | 0.3502 |
| 4 | field_12 | 0.6961 | 0.4729 |

![Top ten combined scores](ranking.png)

## What the numbers mean

The [notebook](../GCS-DIFS.ipynb) reused the [Round 4 run 42a CNN](../../../03-gcs/round-4/README.md). It reached 90.67% accuracy across all 37,369 validation records. The ranking uses a smaller [sample](sample.csv) of 498 distinct validation rows across ten classes. Sample macro F1 started at 73.22%. Only one Evil Twin example was available, so that class carries substantial uncertainty.

1. [Model importance](mpi.csv) measures how much each input contributed to the CNN score for the true class using 256-step Integrated Gradients. The model retained 84 inputs. We [excluded](excluded.csv) four potential identifiers and four constant training fields from ranking. [View the chart](mpi.png).
2. We measured how much sample macro F1 changed when replacing one field at a time with [cluster averages](clusters.csv) learned from training data. Benign rows stayed unchanged. Macro F1 fell for 20 fields, stayed the same for 44 and rose for 12. Equal weights on normalized importance and impact produced the [full ranking](ranking.csv) and [top ten](top10.csv).

## Verification

The checkpoint, source and split hashes, sample, exclusions and clusters matched the local run. [Performance impacts](comparison.csv) matched exactly. Combined scores differed by less than 0.000001. All ten [local examples](local-comparison.csv) matched, though [LIME](lime.csv) had weak fits with R² below 0.32. LIME contributes no weight to the ranking.

This verifies repeatability of our validation analysis. A four-input model has not been trained or tested. Agreement with our local run does not establish exact reproduction of the paper.

[Run settings and versions](checks.json) · The two comparison CSVs supplement the original Colab outputs.

GCS-DIFS.zip SHA-256 `ef154dc9641b2409e2ccc9762d59a41d56b36e5474caa6ee3b1cefbbc0239f9b`
