# Round 1 · Access Point (UAV2-IDS)

[One-page summary](AP-Round-1.pdf) · [Record counts](AP-support.csv)

**Close match.** Our accuracy was slightly higher and macro F1 was almost identical. We used the same overall number of records. We followed the written instruction to test 15%, but the paper’s results table shows 20%.

**Why we ran Round 2.** A count check using a 20% stratified test split at seed 42 matched every class count in Table 10. This does not identify the authors’ exact records. Round 1 retained the source fields. [Continue to Round 2](../round-2/README.md).

**Completed 19 December 2026** · Table 8 settings · Original columns retained · Seed 42

The GPU run stopped after epoch 10. Epoch 5 had the lowest validation loss (0.93033). Five subsequent epochs did not improve it. Independent CPU evaluation of [best.pt](best.pt) on the matching AP test partition reproduced every cell in [confusion.csv](confusion.csv) and all 91,705 correct predictions.

| Run | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Previous one-epoch run, batch 512 | 94,686 | 96.23% | 0.8829 |
| Table 8 settings, batch 2,048 | 94,686 | 96.85% | 0.9699 |
| [Paper, Table 10](https://doi.org/10.3390/drones10070503) | 126,248 | 96.00% | 0.9700 |

**Interpretation.** The paper used a different test count. This is a comparison, not an exact replication. Of the De-authentication rows, 2,791 were predicted as DDoS. Reconnaissance had only three test examples. The model retains identifiers and should be evaluated separately from the audited profile.

![Validation loss and test scores](comparison.png)

## Run files

- [Settings and feature order](settings.json) · [Checkpoint hash and verification](checks.json) · [Epoch history](learning.csv)
- [Class metrics and support](classes.csv) · [Test report](test.json) · [Comparison](comparison.csv)
- [Part 1 instructions](../README.md) · [Training notebook](Part1.ipynb)

Use the original verified AP keep-ids preprocessor and feature order. The checkpoint contains PyTorch weights for the model in [baseline.py](../../resources/part1/baseline.py). The test set contains 11 classes. Training used 441,867 rows and validation used 94,686.

Source archive `ap-keep-ids-table8-35be786e.zip`  
SHA-256 `fec7a838fceb0278d35a1496d2b4bfa7abd9a11e78399e2f22ff9ecaf8ff1f5e`

[Additional Round 1 repeat](repeat/README.md) · The original notebook accepts the original verified archive. To regenerate inputs directly from source, see the [reproduction instructions](../../resources/README.md).
