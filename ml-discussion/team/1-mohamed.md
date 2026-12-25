# 1 · Mohamed: Opening, dataset and preprocessing

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** You go **first**, then **Omar** · **Report sections:** 4.1, 4.2.1, 4.2.2

## Read these

1. [Dataset and preprocessing explained](../preprocessing/README.md): your main page
2. [Overview](../OVERVIEW.md): you open the discussion, so know the whole order

## What to say

Use your own words. This is a guide, not a text to read out.

**Opening (30 seconds)**

> Our project detects attacks on drone networks. We reproduced a 2026 paper called DIFS. We trained a CNN, compared it with Random Forest, found the features that matter most, then attacked both models to see how strong they are.

**The dataset (60 seconds)**

> The dataset is UAV-NIDD, recorded on a real drone testbed. It has three parts: the drone, the access point and the ground control station. Each row is a network record with a label, either normal or an attack. The classes are very uneven. For the drone, training has 135,226 DDoS rows and only 4 Reconnaissance rows.

**Preprocessing (80 seconds)**

> First we kept only labelled rows and fixed the spelling of the labels. Then we turned text into numbers and removed duplicates. After that we split the data: 70% training, 10% validation and 20% testing. Finally we filled the gaps, encoded the categories and scaled the values. Everything was learned from the training rows only, so no information from the test leaked in.

## Numbers to know by heart

| What | Value |
|---|---:|
| UAV: train / validation / test | 594,339 / 83,713 / 169,513 |
| AP: train / validation / test | 441,867 / 63,124 / 126,248 |
| GCS: train / validation / test | 261,743 / 37,369 / 74,779 |
| Features: UAV / AP / GCS | 44 / 50 / 84 |
| Classes: UAV / AP / GCS | 13 / 11 / 10 |
| Split | 70 / 10 / 20 |

## Show this

![Training rows per class](../figures/class-imbalance.png)

## Questions you may get

<details>
<summary><b>Why 70/10/20 and not 70/15/15?</b></summary>

The paper's text says 70/15/15, but its result tables show about 20% test data. Our first rounds used 70/15/15 and the final ones use 70/10/20, so we can compare with the paper fairly.
</details>

<details>
<summary><b>How did you handle uneven classes?</b></summary>

With class weights during training. We did not add or remove rows to balance the classes. We also report macro F1, which treats every class equally.
</details>

<details>
<summary><b>Is there data leakage?</b></summary>

The median, codes and scaler come from training rows only, and no identical record is in two splits. Two risks remain: the split is random, and the models still use identifier and clock columns.
</details>

<details>
<summary><b>Why is GCS different from the GitHub file?</b></summary>

The GitHub version has 44 features and no De-authentication. We used the original workbook with 84 features, because its class counts match the paper.
</details>

> [!WARNING]
> **Don't say:** that we removed the IP addresses and timestamps from the models. They are left out of the DIFS ranking only.

## Hand over

> "Now that the data is clean and split, Omar will explain the first model, the CNN."
