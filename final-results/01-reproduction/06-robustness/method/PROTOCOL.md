# How each cell is measured

[← Robustness phase](../README.md) · [Paper settings](PAPER-SETTINGS.md) · [Timeline](TIMELINE.md)

Every number in Tables 12–17 comes from the same four steps. This page explains them in plain words, then gives the exact definitions.

```mermaid
flowchart LR
    A["Frozen clean CNN<br/>(AP R2 · UAV R2 · GCS R4 42a)"] --> B["Craft attacks on the<br/>original model<br/>FGSM or BIM, ε"]
    B --> C["Initial cell<br/>score the original model<br/>on its own attacks"]
    B --> D["Hardening<br/>clean training rows +<br/>one adversarial copy each<br/>retrain ≤ 10 epochs"]
    D --> E["Retrained cell · transfer<br/>replay the original-model attacks<br/>on the hardened model<br/>(paper §4.5)"]
    D --> F["Retrained cell · white-box<br/>new attacks crafted on the<br/>hardened model<br/>(supplementary)"]
    style C fill:#dbe7ff,stroke:#3b6fd8
    style E fill:#d7f2e8,stroke:#1a9e77
    style F fill:#eeeeee,stroke:#9e9e9e
```

## 1 · The model and the test rows are fixed

Each scenario uses one frozen clean model and one fixed test cohort. The clean side was verified earlier: AP R2 classifies 121,189 of 126,248 test rows correctly, UAV R2 163,213 of 169,513 and GCS R4 42a 67,550 of 74,779. Every Initial cell must reproduce that exact count, or the run stops.

## 2 · The attacks

Inputs are the standardized feature vectors the CNN sees. Attacks move each feature by at most ε in that space.

| Attack | What it does | Settings |
|---|---|---|
| **FGSM** | One step of size ε in the direction that increases the loss most | ε |
| **BIM** | Ten small FGSM steps of size α, each projected back into the ε box | ε, α = ε/T, T = 10 |
| **DIFS-constrained** | The same attacks, but only the 10 DIFS features may move, and each stays within its class's mean ± 1 std | top-10 list, class band |

Full-input attacks use the Adversarial Robustness Toolbox 1.20.1. The DIFS runner uses its own implementation so that it can apply the feature mask and the class band. On the unconstrained case it was checked against ART on 2,048 rows per scenario and agreed with ART's predictions on 100% of them.

## 3 · Hardening (the Retrained cells)

The hardened model starts from the clean model's architecture and is trained on the clean training rows plus one adversarial copy of each, crafted against the original model. Training uses class-weighted cross-entropy, Adam at 0.001, batch 2048 and up to 10 epochs with patience 5 (round 1 allowed up to 20). The checkpoint with the lowest weighted clean validation loss is kept. Test rows are never used for training or for choosing the checkpoint.

## 4 · Scoring

The denominator is always the rows the scored model classifies correctly when clean, as in the paper's Table 7.

| Metric | Definition |
|---|---|
| Clean accuracy | correct clean rows ÷ all test rows |
| **Conditional robust accuracy** | clean-correct rows that stay correct under attack ÷ clean-correct rows |
| Attack success rate (ASR) | 100 − conditional robust accuracy |
| Unconditional accuracy | rows correct under attack ÷ all test rows |

For a Retrained cell there are two ways to attack:

- **Transfer (primary, the paper's protocol).** The attacks are crafted once against the original model and replayed against the hardened model.
- **White-box (supplementary).** New attacks are crafted against the hardened model itself. This is a harder test, and the paper does not report it.

## Checks on every cell

[`code/verify_cells.py`](../code/verify_cells.py) checks each cell before it enters a table:

- The training, test and model hashes match the bundle manifest.
- Initial cells reproduce the frozen clean-correct count exactly.
- ε, α and T are the round's settings, and the label policy is the true label.
- The paired file matches its recorded hash, has one row per test sample, and recounting it reproduces every score.
- Each Retrained cell points to the completed checkpoint of its own training run.
- DIFS cells use the published top-10 IG and LIME lists, identified by hash.

## What is published here and what isn't

Published: scores, settings, training histories and the per-row correctness flags (`paired.csv.gz`: sample ID, clean correct, attacked correct). Not published: checkpoints, input tensors, adversarial examples and cohort data, which stay private.
