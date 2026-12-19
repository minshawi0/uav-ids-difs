# How the robustness phase unfolded · 19 December 2026

[← Robustness phase](../README.md) · Times are UTC (Cairo is UTC+2).

Every step is kept, including the ones that didn't work, because they explain why the results look the way they do.

| Time | Step | Outcome |
|---|---|---|
| Morning | **Audit** of the repo, the runner and the published tables | 4 of 36 cells measured (AP full-input). 32 open: 8 full-input for UAV and GCS, 24 DIFS. Three methodology questions raised: ε, the retraining protocol and the AP pilot label policy. |
| 12:10 | **Kaggle, attempt 1** | The Kaggle account had no datasets, so the AP and UAV bundles were rebuilt from the public sources. Row IDs and clean-correct counts matched the pinned values exactly; file bytes differ, as expected after a rebuild. |
| 12:40 | **Kaggle, attempt 2** after phone verification | Kaggle refused: the account is too new for accelerators, and then too new to run notebooks at all. |
| 12:56 | **CPU fallback** on a 4-core machine | UAV full-input FGSM, then BIM, ran end to end (about 40 minutes per attack family). The DIFS runner was written, smoke-tested and checked against ART. |
| 13:18 | **GCS inputs** arrive from the project VM | The frozen GCS round-4 inputs (`8feb7965…`) and the six-file bundle match every recorded hash. |
| 13:25 | **Colab, attempt 1** from the assistant's own cloud browser | The browser could not connect to any Colab runtime, GPU or CPU. A ready-to-run notebook was placed in the project owner's Drive instead. |
| 13:41 | **Colab, attempt 2**, run by the project owner on a T4 | All 32 open cells finished in about 70 minutes. |
| 15:00 | **Verification** | All 32 cells passed every check in [verify_cells.py](../code/verify_cells.py). The CPU replicates of the same cells agreed on every Initial cell to within 0.08 points. → [Round 1](../round-1-eps-0.1/README.md) |
| 15:20 | **Follow-ups at ε = 0.1** on CPU | The two AP pilot Initial cells were rerun with the verified true-label policy (63.83% and 55.71%, against the pilots' 63.61% and 55.64%). Transfer scores were added for AP and UAV full-input Retrained. |
| 15:25 | **Paper PDF obtained** | Table 8 gives ε = 0.03 and 10 retraining epochs. §2.3 gives α = ε/T. §4.5 describes transfer-style scoring. → [Paper settings](PAPER-SETTINGS.md) |
| 15:41 | **Round 2 starts** with the paper's settings | All 36 cells at ε = 0.03, seed 42, on CPU overnight. A Colab notebook with the same settings and optional seeds 43 and 44 is ready. → [Round 2](../round-2-eps-0.03/README.md) |
| 22:55 | **Commit history cleaned up** at the project owner's request | Commits now list the project owner as the only author. |
| 23:47 | **Round 2 finishes** after 486 minutes on CPU | All 36 cells plus 6 transfer scores passed verification. → [Round 2](../round-2-eps-0.03/README.md) |
| 23:55 | **Tables 18–19 and conclusions** rebuilt from round 2 | → [Tables 18–19](../tables-18-19/README.md) · [Part A conclusions](../../CONCLUSIONS.md) |

## Lessons for the next phase

- Kaggle requires an established account before it runs any notebook. Colab, run from a normal browser, worked first time.
- Every input bundle carries a manifest of hashes, so data rebuilt from public sources can be proven identical in content even when the files' bytes differ.
- A full CPU run of all 36 cells takes about 8 hours; a Colab T4 does the same in about an hour.
- Settings that were assumptions should be written down before the run. Round 1's ε = 0.1 was predeclared and documented, which made it easy to see why its numbers differ once the paper confirmed 0.03.
