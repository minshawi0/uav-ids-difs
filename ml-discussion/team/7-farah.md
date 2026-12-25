# 7 · Farah: Attacks, retraining and the final comparison

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** After **Habiba**, you **close** the discussion · **Report sections:** 4.3.4, 4.3.5, 4.3.6

## Read these

1. [Attacks, retraining and the final comparison](../attacks/README.md): your main page
2. [Random Forest overview](../random-forest/README.md): the fair conclusion

## What to say

Use your own words. This is a guide, not a text to read out.

**The attacks (50 seconds)**

> A real attacker can change traffic slightly to avoid detection. We tested this with two attacks. FGSM makes one step and BIM makes ten small steps. The total change is tiny, 0.03. We attacked all features, and then only the ten DIFS features.

**Results (70 seconds)**

> When all features were attacked on the drone, the CNN kept about 95% of its correct answers and the forest only about 61%. On the access point it was 94% and 90%. When only ten features were attacked, both models stayed above 96%. Then we retrained with the attacked rows. Against the same attacks both reached about 100%. Against new direct attacks they were much weaker, down to 37% for the forest on the ground station.

**Conclusion (60 seconds)**

> Random Forest is better on clean data for all three devices. The CNN is stronger on the drone and access point when all features are attacked. The forest also misses De-authentication on the ground station. So neither model is ready for real use yet. Next we would use more seeds, remove the time and identifier columns, and test stronger attacks.

## Numbers to know by heart

| What | Value |
|---|---:|
| Attack size (ε) | 0.03 |
| UAV, all features, FGSM: CNN / forest | 94.75% / 60.76% |
| AP, all features, FGSM: CNN / forest | 94.54% / 89.47% |
| After retraining, same attacks | 99.76–100% |
| GCS forest, direct attack: before / after | 93.6% / about 37% |
| Clean accuracy, forest: UAV / AP / GCS | 100.00% / 97.45% / 96.82% |
| Clean accuracy, CNN: UAV / AP / GCS | 96.28% / 95.99% / 90.33% |

## Show this

![Attacks on all features](../figures/attacks-all-features.png)

![Clean scores](../figures/clean-scores.png)

## Questions you may get

<details>
<summary><b>Which model is better?</b></summary>

The forest on clean data. The CNN on UAV and AP when all features are attacked. On GCS under attack we can’t tell.
</details>

<details>
<summary><b>Why does the forest get the CNN’s attacks?</b></summary>

FGSM and BIM need gradients and a forest has none. So we build the attack on the CNN and give the same rows to the forest.
</details>

<details>
<summary><b>Why can’t you compare them on GCS?</b></summary>

The CNN faced a direct attack and the forest a copied one, which is easier. So a higher number for the forest does not prove it is stronger.
</details>

<details>
<summary><b>Is the model robust after retraining?</b></summary>

Only against the attacks it was trained on. New direct attacks still work.
</details>

<details>
<summary><b>Would these attacks work on a real network?</b></summary>

We don’t know. We changed numbers in a table and did not send real packets.
</details>

> [!WARNING]
> **Don't say:** "retraining made the models 100% robust", or that the forest is stronger under attack on GCS.

## Hand over

> "That was our work. Thank you, we are ready for your questions."
