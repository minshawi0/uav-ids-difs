# Round 2 · Access Point (UAV2-IDS)

[One-page comparison](AP-Round-2.pdf) · [Round 1](../round-1/README.md) · [Original study, Table 10](https://doi.org/10.3390/drones10070503)

**Selected implementation** · [Training code](AP-Round-2.ipynb) · [Saved weights](best.pt) · [Verify locally](../verify_results.py) · [All rounds](../README.md)

**We nearly matched overall accuracy. The score that gives each class equal weight was lower.** Test counts matched in every class. The original authors’ exact test records remain unknown.

| Run | Test rows | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Paper | 126,248 | 96.00% | 97.00% |
| Round 1 | 94,686 | 96.85% | 96.99% |
| Round 2 | 126,248 | 95.99% | 94.63% |

The 70/10/20 split changes the records and validation set. This comparison cannot isolate the effect of test size. The best validation loss was at epoch 1, followed by five worse epochs. The notebook restored the first checkpoint after epoch 6.

- 121,189 predictions were correct. Of 5,059 errors, 4,823 were De-authentication cases called DDoS.
- The model detected all four Reconnaissance cases and raised two false alarms. This class alone accounts for about 1.82 points of the 2.37-point macro F1 gap against the rounded paper figures.

![AP validation history and scores](comparison.png)

## Verification and reproduction

Run sections 1–3 in [AP-Round-2.ipynb](AP-Round-2.ipynb) to download the source and rebuild the partitions and fitted preprocessor. No training is required for these steps. The original fitted preprocessor is retained in the source ZIP and excluded from GitHub. The row index files refer to the original CSV. The saved manifest describes the original Colab artifacts. Different library versions produced different Parquet and joblib file hashes locally.

On CPU, all three regenerated row index arrays matched exactly. Reloading [best.pt](best.pt) and evaluating the rebuilt test split reproduced every cell in [confusion.csv](confusion.csv), accuracy and macro F1. No additional training was run.

[Settings](settings.json) · [Checks](checks.json) · [Manifest](stats.json) · [History](learning.csv) · [Per-class scores](classes.csv) · [Test report](test.json) · [Comparison](comparison.csv)

Original archive SHA-256 · `e3fae1a7a08615faa574d1a95300a165b031b3c67203f9239861852564e5f5a3`
