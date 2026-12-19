# Access Point · Robustness to missing readings

[Open in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/05-robustness/01-access-point/AP-Robustness.ipynb) · [Round 2 baseline](../../01-access-point/round-2/README.md)

This supplemental experiment measures sensitivity to random logging gaps. The paper’s adversarial evaluation remains open. The saved 50-input CNN stays fixed. This run does not evaluate a model trained on the five DIFS fields.

The notebook downloads the AP archive and pinned checkpoint, checks their contents, and verifies the Round 2 row assignments before scoring 126,248 test rows. It uses a T4 GPU when available and also runs on CPU.

We chose 1%, 5% and 10% additional missing cells across all inputs, with three random masks per rate (seeds 42–44). Within a seed, larger masks include smaller ones. Training medians and modes fill gaps. Variation describes the masks only. Reconnaissance has four test examples.

## Local CPU check

The local run used saved copies of the input archive and checkpoint. The [reference scores](reference-summary.csv) are averages over masks for each rate. [Colab results](colab/README.md) matched every local trial and all 110 per-class records.

| Missing cells | Accuracy | Macro F1 |
|---|---:|---:|
| Clean | 95.99% | 94.63% |
| 1% | 95.63% | 93.94% |
| 5% | 94.01% | 90.22% |
| 10% | 91.70% | 85.85% |

The last cell downloads AP-Robustness.zip with a chart, per-class support and metrics, individual runs, summary and checks.