# 6 · Habiba: DIFS: feature selection for both models

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** After **Mariam**, then **Farah** · **Report sections:** 4.3.2, 4.3.3

## Read these

1. [DIFS explained](../difs/README.md): your main page, with the results of both models
2. “Which features matter most” in the forest pages: [UAV](../random-forest/UAV-UAV1/1-round-and-why.md), [AP](../random-forest/AP-UAV2/1-round-and-why.md), [GCS](../random-forest/GCS-UAV3/1-round-and-why.md)

## What to say

Use your own words. This is a guide, not a text to read out.

**What DIFS is (80 seconds)**

> DIFS means Dual-Impact Feature Selection. Every feature gets two scores. The first is importance: how much the model depends on it. The second is called FPC: we replace the feature with a typical value and see how much the model gets worse. We add half of each and keep the best ten.

**The methods (30 seconds)**

> For the CNN we measured importance with Integrated Gradients and LIME. A forest has no gradients, so there we used SHAP and LIME.

**Results for both models (70 seconds)**

> On the drone, four features are in all four lists, for example the frame length and the data rate. On the access point there are three. On the ground station there are none, so the two models rely on different features. For the forest, the second score is almost always zero, so its ranking comes mostly from SHAP or LIME.

## Numbers to know by heart

| What | Value |
|---|---:|
| Features kept | 10 |
| Score | 0.5 × MPI + 0.5 × FPC |
| CNN, IG and LIME agree: UAV / AP / GCS | 8 / 9 / 3 of 10 |
| Forest, SHAP and LIME agree: UAV / AP / GCS | 8 / 8 / 7 of 10 |
| In all four lists: UAV / AP / GCS | 4 / 3 / 0 |
| Forest features with non-zero FPC: UAV / AP / GCS | 0 of 25 / 1 of 27 / 12 of 76 |

## Show this

![UAV rankings](../figures/uav-difs.png)

The charts for [AP](../figures/ap-difs.png) and [GCS](../figures/gcs-difs.png) are on the DIFS page.

## Questions you may get

<details>
<summary><b>Does IG mean Information Gain?</b></summary>

No. It means Integrated Gradients. It measures how the CNN’s answer changes while the input moves from zero to its real value.
</details>

<details>
<summary><b>Did you train the models on ten features?</b></summary>

No. The models use all features. The ten are used to explain the models and to limit the attacks.
</details>

<details>
<summary><b>Why is FPC zero for the forest?</b></summary>

Probably because its features overlap. When we change one, another gives the same information.
</details>

<details>
<summary><b>Why do you use K-means?</b></summary>

It finds the typical values of each attack. We replace a feature with the centre of its cluster.
</details>

<details>
<summary><b>Why call GCS features field_14 and so on?</b></summary>

The headers in that file look shifted, so we use the column position and don’t claim a meaning.
</details>

> [!WARNING]
> **Don't say:** that the ten features are enough to detect attacks. We did not test that.

## Hand over

> "Now we know the important features. Farah will show what happens when an attacker changes them."
