# 3 · Esmail: The CNN on Access Point and GCS

[Overview](../OVERVIEW.md) · **Time:** 3 minutes · **Turn:** After **Omar**, then **Youssef** · **Report sections:** 4.3.1 (CNN rows)

## Read these

1. [AP: which round and why](../cnn/AP-UAV2/1-round-and-why.md)
2. [GCS: which round and why](../cnn/GCS-UAV3/1-round-and-why.md)
3. [GCS: CNN code explained](../cnn/GCS-UAV3/3-code-explained.md), Steps 1, 2 and 7
4. [AP: CNN code explained](../cnn/AP-UAV2/3-code-explained.md), Steps 2 and 5

## What to say

Use your own words. This is a guide, not a text to read out.

**Access Point (70 seconds)**

> We used the same CNN and changed only the data. For the access point we chose Round 2, because all 11 class counts in its test set match the paper. It got 95.99% accuracy and 94.63% macro F1. Almost all mistakes are De-authentication predicted as DDoS. When we repeated the training with three other seeds, the average was 94.13%.

**Ground control station (80 seconds)**

> The ground station was the hardest. We needed four rounds. Round 2 matched the paper’s test counts but gave only 68%. In Round 3 the same setup gave 84.5%, so we suspected that the training was unstable. In Round 4 we trained the same model five times. The best run got 90.33% and the average of the three other seeds was 78.55%. We report both.

**Weak point (30 seconds)**

> The CNN confuses Scanning with Reconnaissance, and DoS with De-authentication. Its macro F1 on this device is only 67.36%.

## Numbers to know by heart

| What | Value |
|---|---:|
| AP accuracy / macro F1 | 95.99% / 94.63% |
| AP average of 3 other seeds | 94.13% |
| AP: De-authentication as DDoS | 4,823 of 5,059 errors |
| GCS accuracy / macro F1 (best run) | 90.33% / 67.36% |
| GCS average of 3 other seeds | 78.55% |
| Paper, GCS accuracy / macro F1 | 94% / 62% |

## Show this

![GCS confusion matrices](../figures/gcs-confusion.png)

![AP confusion matrices](../figures/ap-confusion.png)

## Questions you may get

<details>
<summary><b>Isn’t choosing the best run cheating?</b></summary>

That is why we also give the average, 78.55%. We chose 42a after seeing the test scores and we say so. It also had the best accuracy and macro F1 on validation in that round.
</details>

<details>
<summary><b>Same seed, but 90% and 64%. How?</b></summary>

Both runs started with the same weights and drifted apart from epoch 1. Deterministic GPU mode was off, so some operations may differ slightly. The logs do not prove that this was the cause.
</details>

<details>
<summary><b>Why is GCS macro F1 higher than the paper’s if accuracy is lower?</b></summary>

Macro F1 gives all ten classes equal weight, so small classes can raise it. Accuracy mostly follows DoS, which is 55% of the test set.
</details>

<details>
<summary><b>Why was the AP model saved after one epoch?</b></summary>

That epoch had the lowest weighted validation loss, 0.053. Accuracy did not improve later.
</details>

<details>
<summary><b>Can AP reach 100%?</b></summary>

No. Some rows have the same features but different labels. The ceiling is about 99.56%.
</details>

> [!WARNING]
> **Don't say:** that the GCS model always gets 90%. Say "our best run got 90.33% and the average is 78.55%".

## Hand over

> "That was the CNN. Youssef will now explain our second model, Random Forest."
