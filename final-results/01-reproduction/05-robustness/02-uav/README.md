# UAV · Robustness to missing readings

[Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/05-robustness/02-uav/UAV-Robustness.ipynb) · [UAV Round 2 baseline](../../02-uav/round-2/README.md) · [AP comparison](../01-access-point/colab/README.md)

The notebook downloads the source archive and pinned Round 2 weights automatically. It checks their hashes and confirms the original split, label order and feature order. A T4 GPU speeds up scoring. CPU also works.

The saved CNN keeps all 44 inputs. The clean check uses 169,513 test rows across 13 classes. It expects 96.28% accuracy and 85.97% macro F1. The paper lists 169,482 test rows. Reconnaissance has only one test example in this split, so its class score is uncertain.

## Comparison with AP

We use the same missing-data protocol as AP. At each rate (1%, 5%, 10%) three seeds (42–44) randomly mark additional cells as missing across all inputs. Higher rates include the cells masked at lower rates within the same seed. Training medians and modes replace missing values. No model training takes place.

The [local CPU reference](reference-summary.csv) uses cached source and model files. The Colab run is pending. The last cell downloads UAV-Robustness.zip with the chart, summary, individual runs, per-class support and scores, and verification details. Error bars show one sample standard deviation across the three masks.

This supplemental experiment measures random data loss. The paper’s adversarial evaluation remains open.
