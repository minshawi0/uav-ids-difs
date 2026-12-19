# UAV · Combined DIFS notebook

[Verified Colab results](colab/README.md) · All 25 ranks matched the reference run.

[Open both phases in Google Colab](https://colab.research.google.com/github/minshawi0/uav-ids-difs/blob/main/final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb) · [Selected UAV Round 2 model](../../02-uav/round-2/README.md) · [AP comparison](../01-access-point/README.md)

Use a standard CPU runtime. The notebook downloads the original UAV archive and saved CNN weights. It checks the source digest, all three row-index files, feature order, class mapping and Round 2 validation metrics. No manual uploads or CNN training are required.

## Analysis

1. Model importance uses 256-step Integrated Gradients and a local LIME check per class. The CNN retains 44 inputs. We exclude 19 identifier, categorical or unreliable fields from ranking.
2. The impact check uses the same 769 validation records. It fits clusters only on training data, leaves normal records unchanged and measures macro F1 changes one field at a time. The final comparison weights normalized importance and impact equally.

The 13 classes contribute up to 64 validation records each. Reconnaissance has only one validation and four training examples. Report its support alongside results. The combined top ten and the stricter group satisfying both criteria answer different questions. The validation sample score is separate from the clean test score. This is an adaptation of [equations 6–8](https://doi.org/10.3390/drones10070503), with the same evaluation choices as AP.

## Output

Section 6 downloads UAV-DIFS.zip. It contains both charts, the scores, top ten, local checks, sample indices, excluded fields, cluster counts and verification metadata. Keep the ZIP intact for comparison.
