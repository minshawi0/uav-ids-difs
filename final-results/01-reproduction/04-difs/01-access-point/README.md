# Access Point · DIFS

[Verified Phase 2 report](phase-2/README.md) · Five of 27 eligible features passed both checks. [Full combined ranking](phase-2/ranking.csv)

## Phase 2 · [Open the automatic Colab notebook](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/01-access-point/AP-DIFS-2.ipynb)

Use a CPU and run sections 1–5 in order. The notebook downloads the source and saved model and includes the verified Phase 1 scores and sample IDs. No uploads or CNN training. Save AP-DIFS-2.zip for review.

We measure macro F1 changes on the same validation sample and use training-only cluster estimates. This differs from scoring the test set. Equal weights and the 2–5 cluster search are project choices. Results measure sensitivity of this classifier. Report the raw changes alongside the combined ranking, especially when many fields tie at zero.

## Phase 1 · Model prediction impact

[Colab verification](colab/README.md) · All 27 eligible features matched the reference order on the same 642 validation examples.

[Open the notebook in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/01-access-point/AP-DIFS-1.ipynb) · [Selected checkpoint](../../01-access-point/round-2/) · [Paper, Eq. 6](https://doi.org/10.3390/drones10070503)

**The strongest eligible signals were the bad-checksum flag, channel frequency and frame encapsulation type.** These are associations learned by this CNN. Capture settings may influence them. This is the model-importance stage of DIFS. It does not establish the final combined feature list.

![Access Point importance](results/mpi.png)

## What we checked

The saved Round 2 model reproduced its logged validation accuracy (95.97%) and weighted loss (0.05338) on 63,124 validation records. We checked original split row fingerprints and model weights. Rebuilt Parquet files had different byte hashes from the Colab exports, so byte-for-byte data identity is unconfirmed. No test records entered attribution, and the CNN was never retrained.

The model requires all 50 inputs. We retained them during inference, then excluded 23 fields under the repository’s identifier, unreliable-field and categorical rules. No category codes appear among the 27 ranked fields. This differs from training a reduced model. The existing numeric-only diagnostic remains separate.

## Method and limits

We used 64 validation examples per class where available (642 total, including only two Reconnaissance records). Integrated Gradients measures contributions to the true class logit from standardized zero. We averaged absolute contributions and min-max normalized eligible scores. The top ten kept the same order at 64 and 256 integration steps on the same examples. Median absolute completeness error fell from 0.0974 to 0.0208. This checks numerical sensitivity only.

LIME used up to 512 training examples per class as background and 1,024 samples for the least confident true-class example in each sampled class. The local fits for DDoS, Replay and Reconnaissance had near-zero R². They offer little confirmation of the global ranking. Local weights do not contribute to the MPI score.

[Ranking](results/mpi.csv) · [Excluded fields](results/excluded.csv) · [Local checks](results/lime.csv) · [Sample indices](results/sample.csv) · [Versions](results/checks.json) · [64-step check](preliminary/mpi.csv)

## Reproduce

Section 3 now downloads the source archive and AP weights automatically, verifies their digests and rebuilds the inputs. No ZIP upload is required. To recreate the optional offline bundle, run the [AP Round 2 notebook](../../01-access-point/round-2/AP-Round-2.ipynb) through section 3 only. From an empty directory run the following command, replacing paths with the prepared folder and the checked-out Round 2 folder containing best.pt.

```sh
python /path/to/prepare_inputs.py /path/to/work/ap/keep-ids /path/to/final-results/01-reproduction/01-access-point/round-2
```

[Preparation script](prepare_inputs.py) · [Notebook source](AP-DIFS-1.ipynb)
