# 4 · Youssef: How Random Forest works, and the forest on Access Point

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** After **Esmail**, then **Mariam** · **Report sections:** 4.2.5, 4.2.6

## Read these

1. [AP: Random Forest code explained](../random-forest/AP-UAV2/3-code-explained.md): the idea, Steps 1 and 2
2. [AP: Random Forest results](../random-forest/AP-UAV2/1-round-and-why.md)
3. [Random Forest overview](../random-forest/README.md)

## What to say

Use your own words. This is a guide, not a text to read out.

**How Random Forest works (90 seconds)**

> A decision tree asks yes or no questions about the features until it reaches an answer. One tree can memorise the training data. So Random Forest builds 100 different trees. Each tree gets a random sample of rows, and each question can use only a random group of features. The forest averages the answers of all the trees, and the class with the highest result wins.

**Our setup (30 seconds)**

> We gave the forest exactly the same rows as the CNN, so the comparison is fair. We trained it with and without class weights and kept the version that was better on validation, which was the weighted one.

**Result on Access Point (60 seconds)**

> On the access point the forest got 97.45% accuracy and 97.53% macro F1. That is better than the CNN on every clean score. It made 3,218 mistakes, and all but two were between De-authentication and DDoS. So it has the same main problem as the CNN, but smaller.

## Numbers to know by heart

| What | Value |
|---|---:|
| Trees | 100 |
| Minimum rows in a leaf | 2 |
| Share of rows drawn for each tree | 50% |
| AP accuracy, forest / CNN | 97.45% / 95.99% |
| AP macro F1, forest / CNN | 97.53% / 94.63% |
| Errors between De-authentication and DDoS | 3,216 of 3,218 |

## Show this

![AP F1 for each class](../figures/ap-class-f1.png)

## Questions you may get

<details>
<summary><b>Why is there only one round?</b></summary>

The CNN rounds were needed to find the right split and check stability. The forest reused the final split. It should still be repeated with other seeds.
</details>

<details>
<summary><b>Is it majority voting?</b></summary>

Almost. In scikit-learn each tree gives probabilities, and the forest averages them. Then the highest class wins.
</details>

<details>
<summary><b>Why does it beat the CNN?</b></summary>

A forest uses one column at a time, which suits table data. The CNN assumes that neighbouring columns are related, and here the column order has no real meaning.
</details>

<details>
<summary><b>Does the forest need scaling?</b></summary>

No, but we gave it the same scaled data so the comparison is fair.
</details>

<details>
<summary><b>Does it have epochs?</b></summary>

No. The trees are built once. There is no learning rate or backpropagation.
</details>

> [!WARNING]
> **Don't say:** that the forest is more stable than the CNN. We trained it only once.

## Hand over

> "The forest did well here. Mariam will show the other two devices, where the results need more care."
