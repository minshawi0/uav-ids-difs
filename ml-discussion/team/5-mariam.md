# 5 · Mariam: The forest on UAV and GCS

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** After **Youssef**, then **Habiba** · **Report sections:** 4.3.1 (RF rows)

## Read these

1. [UAV: Random Forest results](../random-forest/UAV-UAV1/1-round-and-why.md)
2. [GCS: Random Forest results](../random-forest/GCS-UAV3/1-round-and-why.md)
3. [UAV: Random Forest code explained](../random-forest/UAV-UAV1/3-code-explained.md), Step 2 and the questions

## What to say

Use your own words. This is a guide, not a text to read out.

**UAV: why 100% is not real (90 seconds)**

> On the drone data the forest got 100% accuracy after rounding, with only two mistakes in 169,513 rows. We did not trust this, so we checked. The data has columns like time and IP address. They can tell the model when a packet was recorded instead of what the attack looks like. When we removed those 19 columns, accuracy fell to 95.86% and macro F1 to 78.76%.

**GCS: better, with a serious gap (90 seconds)**

> On the ground station the forest got 96.82%, against 90.33% for the best CNN run. But accuracy hides a problem. The test has 264 De-authentication attacks and the forest caught none of them. It called all of them DoS. The reason is likely that the two look almost the same and DoS has far more training rows.

## Numbers to know by heart

| What | Value |
|---|---:|
| UAV accuracy / macro F1 | 99.9988% / 92.31% |
| UAV without identifiers and clocks | 95.86% / 78.76% |
| GCS accuracy, forest / CNN | 96.82% / 90.33% |
| GCS macro F1, forest / CNN | 78.30% / 67.36% |
| GCS De-authentication caught, forest | 0 of 264 |
| GCS De-authentication caught, CNN | 87 of 264 |

## Show this

![GCS F1 for each class](../figures/gcs-class-f1.png)

![UAV F1 for each class](../figures/uav-class-f1.png)

## Questions you may get

<details>
<summary><b>100% accuracy, but macro F1 is 92.31%?</b></summary>

There is one Reconnaissance row in the test and the forest got it wrong. That class scores 0% and the other twelve about 100%. 12 / 13 = 92.31%.
</details>

<details>
<summary><b>Then why didn’t you remove those columns?</b></summary>

We kept the paper’s number of inputs to compare fairly. The test without them was an extra check on the UAV forest.
</details>

<details>
<summary><b>Did the CNN use those columns too?</b></summary>

Yes, so its 96.28% has the same risk. We did not train the CNN without them, so we can’t compare 95.86% with 96.28%.
</details>

<details>
<summary><b>How can accuracy be high if one attack is never found?</b></summary>

De-authentication is only 264 of 74,779 rows, about 0.35%. That is why we also look at macro F1 and the score of each class.
</details>

<details>
<summary><b>Did you test GCS and AP without those columns?</b></summary>

Not yet. It is one of our next steps.
</details>

> [!WARNING]
> **Don't say:** "our forest is 100% accurate" without explaining the time and identifier columns.

## Hand over

> "So the models use different information. Habiba will show which features matter most to each one."
