# Attacks, retraining and the final comparison

[Overview](../OVERVIEW.md) · Before this: [DIFS](../difs/README.md) · Full CNN results: [robustness report](../../final-results/01-reproduction/06-robustness/round-2-eps-0.03/README.md) · Full forest results: [CSV files](../random-forest/results/)

> [!NOTE]
> **In one sentence:** we make very small changes to the input to fool each model, train again with those changed rows, test again, and then compare the CNN with Random Forest.

## Why attack our own models?

A real attacker can change their traffic slightly to avoid detection. A model that scores 96% on normal test data may fail when the input is changed on purpose. This is called an **adversarial attack** (technique AML.T0015 in MITRE ATLAS).

```mermaid
flowchart LR
    A["Original models"] --> B["Build attacked rows<br/>FGSM or BIM"]
    B --> C["Test the<br/>original models"]
    B --> D["Retrain on<br/>clean + attacked rows"]
    D --> E["Test again:<br/>same attacks"]
    D --> F["Test again:<br/>new direct attacks"]
    style C fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style E fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
    style F fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
```

## The two attacks

| | FGSM | BIM |
|---|---|---|
| Full name | Fast Gradient Sign Method | Basic Iterative Method |
| Steps | 1 | 10 |
| Size of each step | 0.03 | 0.003 |
| Largest total change | 0.03 | 0.03 |

**The idea:** the gradient shows which direction increases the model's error. The attack moves every feature a little in that direction.

> attacked row = row + 0.03 × sign(gradient)

The values are standardized, so **0.03 means 3% of one standard deviation**. That is a very small change.

**Two versions of each attack**
- **All features:** every input may change.
- **Top 10 only:** only the ten DIFS features may change, and each must stay in a normal range for its class (mean ± 1 standard deviation). This is closer to a realistic attack.

**Why does the forest get the CNN's attacks?** FGSM and BIM need gradients and a forest has none. So we build the attack on the CNN and give the same rows to the forest. We call this a **copied** attack (also called transfer). We also ran a **direct** attack on the forest: 100 random tries on each of 1,000 rows.

## How to read the numbers

Every number is the **share of correct rows that stay correct after the attack**. Higher is better. Each cell shows **FGSM / BIM**.

## Results before retraining

| Device | Attacked features | CNN, direct | Forest, copied | Forest, direct |
|---|---|---:|---:|---:|
| UAV | All features | 94.75 / 94.69 | 60.76 / 61.86 | 26.60 / 26.60 |
| UAV | Top 10 (IG / SHAP) | 99.88 / 99.88 | 99.93 / 99.94 | 99.10 / 99.10 |
| UAV | Top 10 (LIME) | 99.89 / 99.89 | 99.65 / 99.64 | 99.30 / 99.30 |
| AP | All features | 94.54 / 94.32 | 89.47 / 89.75 | 58.10 / 58.10 |
| AP | Top 10 (IG / SHAP) | 99.41 / 99.41 | 99.97 / 99.97 | 100.00 / 100.00 |
| AP | Top 10 (LIME) | 99.14 / 99.13 | 99.97 / 99.97 | 100.00 / 100.00 |
| GCS | All features | 91.95 / 91.36 | 95.01 / 95.72 | 93.60 / 93.60 |
| GCS | Top 10 (IG / SHAP) | 98.67 / 98.65 | 99.10 / 99.08 | 96.60 / 96.60 |
| GCS | Top 10 (LIME) | 99.40 / 99.39 | 99.98 / 99.98 | 99.20 / 99.20 |

![Attacks on all features](../figures/attacks-all-features.png)

- **All features, UAV:** the forest drops to about 61% and the CNN keeps about 95%. This is the clearest result against the forest.
- **All features, AP:** the forest is about 5 points lower.
- **All features, GCS:** the forest looks better, but its copied attack is an easier test than the CNN's direct attack. **We can't say which one is stronger.**
- **Top 10 only:** both models stay above 96%. Changing ten features inside a normal range rarely fools them.

## Results after retraining

Each model is trained again on its clean training rows plus one attacked copy of each.

| Device | Attacked features | CNN, copied | Forest, copied | CNN, direct | Forest, direct |
|---|---|---:|---:|---:|---:|
| UAV | All features | 99.99 / 99.99 | 100.00 / 100.00 | 83.37 / 76.42 | 57.20 / 41.30 |
| UAV | Top 10 (IG / SHAP) | 100.00 / 100.00 | 100.00 / 100.00 | 97.83 / 97.94 | 100.00 / 99.90 |
| UAV | Top 10 (LIME) | 100.00 / 100.00 | 100.00 / 100.00 | 97.74 / 97.91 | 99.40 / 99.20 |
| AP | All features | 99.98 / 99.97 | 100.00 / 100.00 | 88.43 / 86.24 | 71.40 / 70.90 |
| AP | Top 10 (IG / SHAP) | 100.00 / 100.00 | 100.00 / 100.00 | 95.20 / 97.22 | 97.10 / 97.30 |
| AP | Top 10 (LIME) | 99.96 / 99.99 | 100.00 / 100.00 | 97.40 / 96.28 | 96.30 / 96.80 |
| GCS | All features | 100.00 / 100.00 | 100.00 / 100.00 | 43.79 / 59.84 | 37.10 / 36.80 |
| GCS | Top 10 (IG / SHAP) | 99.94 / 100.00 | 100.00 / 100.00 | 95.35 / 83.25 | 60.30 / 65.20 |
| GCS | Top 10 (LIME) | 99.76 / 100.00 | 100.00 / 100.00 | 62.43 / 95.14 | 92.50 / 92.60 |

- **Against the old attacks, both models reach about 100%.** This is the test the paper reports.
- **Against new direct attacks they are much weaker.** With all features attacked, the CNN falls to 43.79% and the forest to 36.8% on GCS.
- **On GCS, retraining made the forest's direct score worse:** 93.6% before and about 37% after, with all features.

> [!WARNING]
> Don't say "retraining made the model 100% robust". Say "100% against the same attacks it was trained on".
> Don't rank the two *direct* columns. The CNN faces a gradient attack and the forest faces random tries.

### Did retraining hurt normal accuracy?

| Device | CNN before | CNN after (lowest–highest) | Forest before | Forest after (lowest–highest) |
|---|---:|---:|---:|---:|
| UAV | 96.28 | 96.39–96.70 | 100.00 | 100.00–100.00 |
| AP | 95.99 | 94.04–97.17 | 97.45 | 97.39–97.58 |
| GCS | 90.33 | 56.44–95.37 | 96.82 | 96.79–96.84 |

The forest keeps its clean accuracy. The CNN does too on UAV and AP, but on GCS it can fall as low as 56.44%.

## Extra test: the forest with the CNN's feature lists

Here only the features chosen by the **CNN's** DIFS are attacked on the forest.

| Device | List | Before, copied | Before, direct | After, copied | After, direct |
|---|---|---:|---:|---:|---:|
| UAV | CNN IG | 99.64 / 99.63 | 99.10 / 99.10 | 100.00 / 100.00 | 100.00 / 99.70 |
| UAV | CNN LIME | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 |
| AP | CNN IG | 99.98 / 99.98 | 100.00 / 100.00 | 100.00 / 100.00 | 97.40 / 97.60 |
| AP | CNN LIME | 99.98 / 99.98 | 100.00 / 100.00 | 100.00 / 100.00 | 97.60 / 98.00 |
| GCS | CNN IG | 99.16 / 99.17 | 99.00 / 99.00 | 100.00 / 100.00 | 75.30 / 84.00 |
| GCS | CNN LIME | 99.32 / 99.33 | 99.30 / 99.30 | 100.00 / 100.00 | 77.00 / 61.90 |

The forest barely reacts before retraining (99% or more). The forest was **not** trained on these ten features only. The lists decide which features the attack may change.

## Final comparison: CNN or Random Forest?

![Clean scores](../figures/clean-scores.png)

| Question | CNN | Random Forest | Better |
|---|---|---|---|
| Accuracy on clean data | 96.28 / 95.99 / 90.33 | 100.00 / 97.45 / 96.82 | **Forest** on all three |
| Macro F1 on clean data | 85.97 / 94.63 / 67.36 | 92.31 / 97.53 / 78.30 | **Forest** on all three |
| All features attacked, UAV and AP | About 94–95 | 61 and 90 | **CNN** |
| All features attacked, GCS | About 92 | About 95 | Can't tell |
| Clean accuracy after retraining | Drops on GCS | Stable | **Forest** |
| De-authentication on GCS | Catches 87 of 264 | Catches **0** of 264 | CNN, but both are weak |
| Known instability | GCS runs from 63.59% to 90.33% | Run once, unknown | Can't tell |

*Scores are UAV / AP / GCS, in percent.*

> [!IMPORTANT]
> **Our conclusion:** Random Forest is better on clean data for all three devices, but it is weaker than the CNN on UAV and AP when all features are attacked, and it misses De-authentication completely on GCS. **Neither model is ready for real use as it is.**

## Limits to say openly

- The forest and the attack tests were run with one seed (42).
- Both models use identifier and clock columns. On UAV the forest falls from 99.9994% to 95.86% without them.
- The attacks change numbers in a table. We did not send changed packets over a real network.

## What we would do next

1. Repeat the forest and the attacks with seeds 43 and 44.
2. Train both models without identifier and clock columns.
3. Split by time instead of at random.
4. Use a stronger direct attack on the forest.

## Questions the professor may ask

**Which model would you choose?**
For clean detection, the forest. If the attacker can change the input, the CNN on UAV and AP. We would first retrain both without the identifier and clock columns.

**Why is BIM not always stronger than FGSM?**
Both have the same limit of 0.03. With such a small limit, ten small steps end close to one big step.

**Why did retraining make some direct scores worse?**
The model learns to handle the old attacked rows and may not learn general protection. New attacks find other weak points.

**What is a white-box attack?**
The attacker knows the model from the inside. FGSM and BIM on the CNN are white-box. The random attack on the forest is black-box, because it only sees the answers.

**What is the attack success rate?**
100% minus our number. If 94.75% of rows stay correct, the attack succeeded on 5.25%.
