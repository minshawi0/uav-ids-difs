# GCS baseline investigation

**The largest difference is how often the CNN calls DoS traffic De-authentication.** Round 2 missed the published accuracy by 25.60 points. Its 19,188 errors in this one direction cost 25.66 points of accuracy. That arithmetic describes the size of the problem. It does not show that fixing it is possible without other errors.

## What changed on the same data?

Both saved models were evaluated on the 37,369 validation rows shared by the two runs. Both models used those rows for checkpoint selection. This comparison diagnoses behavior, not generalization.

| Same validation rows | Round 1 | Round 2 |
|---|---:|---:|
| Accuracy | 79.12% | 68.75% |
| Weighted loss, lower is better | 0.39356 | 0.31442 |
| Ordinary loss, lower is better | 0.37966 | 0.50132 |
| De-authentication caught out of 132 | 92 | 115 |
| DoS called De-authentication out of 20,663 | 5,610 | 9,503 |

The training set contains 144,681 DoS and 925 De-authentication examples. Inverse-frequency weighting gives a De-authentication example 156.4 times the weight of a DoS example for the same individual loss. Round 2 improves the weighted objective while losing accuracy. The comparison does not isolate the causal effect of weighting because both runs used it.

### Similar inputs

Of 41,337 DoS test cases, 36,563 matched at least one De-authentication case in the same test partition on every standardized field except possibly field 02. This includes 18,394 of the 19,188 DoS cases called De-authentication. Only 208 DoS cases matched a De-authentication case on all 84 inputs. Near matches are common even among correctly classified cases. This exploratory check used field 02 because it varies among otherwise similar records. It did not remove a model input, and does not establish that field's physical meaning or prove a cause.

## Paper versus implementation

Reference: [Alsaraireh et al., sections 4.2.1–4.2.2, experimental setup and Tables 6, 8 and 11](https://doi.org/10.3390/drones10070503). Compare the [Round 2 code](round-2/GCS-Round-2.ipynb), [settings](round-2/settings.json) and [history](round-2/learning.csv).

- **Architecture and optimization.** The three CNN blocks (64/128/256), pooling, dense widths (512/256), dropout 0.3, Adam at 0.001, batch 2,048 and inverse-frequency training loss follow the description. PyTorch cross-entropy accepts logits. The GCS model uses the ten observed classes. The paper’s generic output description lists eleven.
- **Preprocessing.** The original workbook yields all ten Table 6 counts after raw-label deduplication. Median imputation, category codes and StandardScaler follow the broad method. We fit on training rows only. The workbook headers appear misaligned, particularly A and C, which contain addresses. We retained 84 positional inputs. The authors’ exact feature mapping and fitted transforms remain unknown.
- **Partitions.** Section 4.2.1 gives 70/15/15. The experimental setup also describes a 70/30 split with three seeds. Table 11 uses about 20% of Table 6. We used seed 42 and grouped identical inputs. Round 2 matched class counts by design and reused some Round 1 validation rows in testing. No exact record match is claimed.
- **Selection.** Both runs scheduled learning-rate reductions and selected weights by class-weighted validation loss. The paper specifies inverse-frequency training loss and a validation-loss scheduler, but does not clearly resolve validation weighting or the checkpoint criterion. The prose gives patience 10, Table 8 gives 5, and we used 5. Round 2 completed all 20 epochs, so the early stopping limit did not cut it short. Epoch 19 minimized weighted loss with 68.75% validation accuracy. Epoch 17 reached 86.25% validation accuracy. Only epoch 19 weights were saved. Epoch 17 test accuracy is unknown.
- **Environment.** The paper reports Python 3.8, PyTorch 1.9.0, scikit-learn 1.0.2 and RTX 3090 GPUs. The saved Round 2 configuration reports PyTorch 2.14.1+cu130 and scikit-learn 1.6.1 on CUDA. The single-seed runs cannot assess variability.

## Recommended next experiment

Keep Round 2 preprocessing, partitions, seed, training loss and scheduler fixed. In one training run retain checkpoints for minimum weighted validation loss, minimum ordinary validation loss and maximum validation accuracy. Compare them on validation macro F1, accuracy and both classes’ recall. Predefine the selection rule before further testing. Treat previous test results as exploratory and reserve fresh captures for independent confirmation. [Round 3](round-3/README.md) completed this experiment. Selection improved test accuracy by 0.81 points within the run. The larger change between runs remains unexplained.

## Reproduce the diagnosis without training

From a checkout containing this folder, prepare the Round 2 data through notebook section 3. Point the first argument at the generated directory containing the three Parquet files and row indices. The second argument is this folder with both saved runs.

```sh
python diagnose.py /path/to/work/gcs/keep-ids .
```

[Script](diagnose.py) · [Recorded output](diagnostics.txt) · [Round 1](round-1/README.md) · [Round 2](round-2/README.md)
