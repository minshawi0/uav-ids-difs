# GCS · Combined DIFS notebook

[Verified Colab results](colab/README.md) · All 76 ranks matched the reference run.

[Open both phases in Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/03-gcs/GCS-DIFS.ipynb) · [Selected Round 4 model](../../03-gcs/round-4/README.md)

Use a fresh CPU session. The [notebook](GCS-DIFS.ipynb) downloads the pinned 42a checkpoint and reads the GCS workbook from Figshare file 48745870. It requests just the needed archive ranges when supported. It also accepts the verified GCS-Round-4-inputs.zip if already present. No CNN training is involved.

The workflow verifies the source, split fingerprints and checkpoint, then checks validation accuracy (90.67%) and weighted loss (0.35615). Round 4 retained the Round 2 split of 261,743 training, 37,369 validation and 74,779 test records.

## Interpretation

The CNN uses 84 inputs. Because the original headers appear misaligned, field numbers identify column positions. The ranking excludes positions 1–4 as potential identifiers and 26–29 as training constants.

1. Integrated Gradients measures model importance on 498 validation examples from ten classes, with up to 64 per class. LIME provides separate local explanations. Only one Evil Twin validation example is available.
2. The impact check measures changes in macro F1 on those same examples using class clusters fitted on training data. Benign rows stay unchanged. The combined score gives equal weight to normalized importance and performance impact.

The final cell validates and downloads GCS-DIFS.zip with both charts, rankings, sample IDs, exclusions, cluster details, local explanations and run checks. These are validation diagnostics. They do not measure a reduced model's test accuracy.
