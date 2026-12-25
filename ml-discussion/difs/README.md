# DIFS explained · results for the CNN and Random Forest

[Overview](../OVERVIEW.md) · Before this: [CNN](../cnn/README.md) and [Random Forest](../random-forest/README.md) · Next: [Attacks and final comparison](../attacks/README.md)

> [!NOTE]
> **In one sentence:** DIFS (Dual-Impact Feature Selection) gives every feature two scores, how much the model depends on it and how much the model gets worse without its detail, then keeps the ten best.

## Why we need it

A model has 44 to 84 inputs. DIFS answers two questions:
1. **Which features really drive the decision?** This helps explain the model.
2. **Which features should we worry about in an attack?** The next step attacks only these ten and compares that with attacking everything.

> [!IMPORTANT]
> We did **not** train a new model on ten features. The CNN and the forest still use all features. The ten features are used to explain the models and to limit the attacks.

## How it works

```mermaid
flowchart TD
    A["Trained model + validation rows"] --> B["Leave out identifiers,<br/>clocks and unreliable columns"]
    B --> C["MPI: importance<br/>CNN: IG or LIME<br/>Forest: SHAP or LIME"]
    B --> D["FPC: replace a feature with<br/>its cluster centre and measure<br/>the drop in macro F1"]
    C --> E["Scale both to 0–1"]
    D --> E
    E --> F["Score = 0.5 × MPI + 0.5 × FPC"]
    F --> G["Sort and keep the top 10"]
    style C fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style D fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
    style G fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

### Half 1 · MPI (Model Performance Impact)

| Method | Used on | Simple explanation |
|---|---|---|
| **IG** (Integrated Gradients) | CNN | Start from an all-zero record and move to the real one in 256 small steps. Add up how strongly each feature changes the answer on the way |
| **SHAP** | Random Forest | Share the prediction fairly between the features, like sharing a prize between players |
| **LIME** | Both | Make 1,024 small changes around one record and fit a simple model that shows which features matter there |

**IG means Integrated Gradients, not Information Gain.**

**Why not IG on the forest?** IG needs gradients. A forest is made of yes/no questions and has none, so SHAP takes its place.

### Half 2 · FPC (Functionality Preservation Criterion)

1. For each attack class, group the training rows into 2 to 5 clusters with **K-means**. The silhouette score picks the best number.
2. Take one feature and replace its value with the centre of the row's cluster.
3. Measure macro F1 again. **A bigger drop means a more important feature.**

Normal traffic is not changed, because the question is about attacks.

This is the forest version, from [the code](../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 90–96. The CNN notebook does the same thing:

```python
macro = lambda a: f1_score(y, rf.predict(a), average="macro", zero_division=0)
base, out = macro(x), []
for j in cols:
    changed = x.copy()
    changed[:, j] = centres[:, j]
    out.append(base - macro(changed))
return np.array(out)
```

### Joining the halves

```python
score = 0.5 * norm(mpi[cols]) + 0.5 * norm(fpc)
```

`norm` scales each half between 0 and 1, so neither one dominates.

**Worked example (CNN, AP, IG):** `wlan.fc.moredata` has a scaled importance of 0.302 and a scaled FPC of 1.000. Score = 0.5 × 0.302 + 0.5 × 1.000 = **0.651**, which is rank 1.

### The settings

| | UAV | AP | GCS |
|---|---:|---:|---:|
| Model inputs | 44 | 50 | 84 |
| Features that may be ranked | 25 | 27 | 76 |
| Validation rows used (up to 64 per class) | 769 | 642 | 498 |
| CNN: features with a positive FPC | 3 | 5 | 20 |
| Forest: features with a non-zero FPC | 0 | 1 | 12 |

## Results

### UAV (UAV1)

![UAV rankings](../figures/uav-difs.png)

| Rank | CNN: IG + FPC | CNN: LIME + FPC | Forest: SHAP + FPC | Forest: LIME + FPC |
|---:|---|---|---|---|
| 1 | `radiotap.channel.freq` | **`frame.len`** | **`frame.encap_type`** | **`frame.encap_type`** |
| 2 | **`frame.encap_type`** | `frame.time_delta_displayed` | `radiotap.dbm_antsignal` | `radiotap.dbm_antsignal` |
| 3 | `wlan.fixed.capabilities.ess` | `wlan.fixed.capabilities.ess` | `udp.dstport` | `udp.dstport` |
| 4 | **`frame.len`** | `radiotap.channel.freq` | `wlan.fcs.bad_checksum` | `wlan.fcs.bad_checksum` |
| 5 | **`radiotap.datarate`** | **`wlan.rsn.capabilities.mfpc`** | `udp.length` | **`radiotap.datarate`** |
| 6 | `radiotap.dbm_antsignal` | **`frame.encap_type`** | **`wlan.rsn.capabilities.mfpc`** | `udp.srcport` |
| 7 | `frame.time_delta_displayed` | `radiotap.channel.flags.ofdm` | **`frame.len`** | `udp.length` |
| 8 | `radiotap.length` | `radiotap.present.tsft` | **`radiotap.datarate`** | **`frame.len`** |
| 9 | `radiotap.channel.flags.ofdm` | `wlan_radio.phy` | `arp.proto.type` | **`wlan.rsn.capabilities.mfpc`** |
| 10 | **`wlan.rsn.capabilities.mfpc`** | **`radiotap.datarate`** | `frame.time_delta_displayed` | `radiotap.length` |

**Bold** = in all four lists.

- **Four features are in all four lists:** `frame.encap_type`, `frame.len`, `radiotap.datarate` and `wlan.rsn.capabilities.mfpc`. These are the safest ones to call important on this device.
- **CNN:** the channel frequency is first with IG, and the frame length is first with LIME.
- **Random Forest:** SHAP and LIME give the same first four. The UDP port is high for the forest but is not in either CNN list.
- **FPC:** 3 of 25 features lower the CNN's macro F1. For the forest, none does.

### Access Point (UAV2)

![AP rankings](../figures/ap-difs.png)

| Rank | CNN: IG + FPC | CNN: LIME + FPC | Forest: SHAP + FPC | Forest: LIME + FPC |
|---:|---|---|---|---|
| 1 | `wlan.fc.moredata` | `wlan.fc.moredata` | **`frame.len`** | **`frame.len`** |
| 2 | **`wlan.fcs.bad_checksum`** | `frame.time_delta_displayed` | `frame.encap_type` | `frame.encap_type` |
| 3 | `radiotap.channel.freq` | `wlan.duration` | `udp.dstport` | **`wlan.fc.retry`** |
| 4 | `radiotap.length` | **`wlan.fcs.bad_checksum`** | **`wlan.fcs.bad_checksum`** | **`wlan.fcs.bad_checksum`** |
| 5 | `radiotap.present.tsft` | **`wlan.fc.retry`** | `radiotap.datarate` | `udp.dstport` |
| 6 | `frame.encap_type` | `radiotap.length` | **`wlan.fc.retry`** | `radiotap.datarate` |
| 7 | **`wlan.fc.retry`** | **`frame.len`** | `udp.srcport` | `frame.time_delta_displayed` |
| 8 | `radiotap.channel.flags.ofdm` | `radiotap.channel.flags.ofdm` | `frame.time_delta_displayed` | `radiotap.dbm_antsignal` |
| 9 | **`frame.len`** | `radiotap.present.tsft` | `radiotap.dbm_antsignal` | `radiotap.channel.freq` |
| 10 | `wlan.duration` | `radiotap.channel.freq` | `udp.length` | `wlan.fc.moredata` |

**Bold** = in all four lists.

- **Three features are in all four lists:** `frame.len`, `wlan.fc.retry` and `wlan.fcs.bad_checksum`.
- **CNN:** `wlan.fc.moredata` is first in both lists. Replacing it lowers macro F1 by 5.3 points, the largest FPC of all three devices.
- **Random Forest:** `frame.len` is first in both lists.
- **FPC:** 5 of 27 features lower the CNN's macro F1. For the forest, only one is not zero and it is negative. Because of the scaling, all other forest features get the same 0.5 from FPC, so their scores start at 0.5.

### GCS (UAV3)

![GCS rankings](../figures/gcs-difs.png)

| Rank | CNN: IG + FPC | CNN: LIME + FPC | Forest: SHAP + FPC | Forest: LIME + FPC |
|---:|---|---|---|---|
| 1 | `field_81` | `field_06` | `field_14` | `field_51` |
| 2 | `field_11` | `field_81` | `field_15` | `field_19` |
| 3 | `field_10` | `field_15` | `field_16` | `field_15` |
| 4 | `field_12` | `field_07` | `field_83` | `field_10` |
| 5 | `field_16` | `field_30` | `field_71` | `field_83` |
| 6 | `field_22` | `field_12` | `field_10` | `field_14` |
| 7 | `field_30` | `field_21` | `field_72` | `field_24` |
| 8 | `field_31` | `field_80` | `field_81` | `field_71` |
| 9 | `field_23` | `field_62` | `field_19` | `field_16` |
| 10 | `field_39` | `field_64` | `field_58` | `field_18` |



- **No feature is in all four lists.** The two models, and even the CNN's two methods, rely on different features here.
- **CNN:** IG and LIME agree on only 3 of 10.
- **Random Forest:** SHAP and LIME agree on 7 of 10.
- **FPC:** 20 of 76 features lower the CNN's macro F1. For the forest, 12 are not zero.
- The names are column **positions**, because the workbook's headers look shifted. Don't say what a field means.

## Do the methods agree?

How many of the ten features two lists share:

| Lists compared | UAV | AP | GCS |
|---|---:|---:|---:|
| CNN: IG and LIME | 8 | 9 | 3 |
| Forest: SHAP and LIME | 8 | 8 | 7 |
| CNN IG and forest SHAP | 6 | 4 | 3 |

- **Inside one model, the two methods mostly agree**, except for the CNN on GCS.
- **The two models agree less with each other.** A CNN reads groups of neighbouring columns and a forest asks about one column at a time, so they can solve the same task in different ways.
- The two lists of one model share the same FPC half, so some of the agreement is built in.

## What we can and can't conclude

**We can say:**
- Frame length, encapsulation type, data rate and the bad-checksum flag come up often on UAV and AP.
- For the forest, the ranking is almost entirely SHAP or LIME, because FPC is mostly zero. A likely reason is that its features overlap, so another feature covers for the one we changed.

**We can't say:**
- That these ten features alone are enough. We did not train on ten features.
- That a changed packet would still work as a real attack. FPC measures the effect on the model, not on the network.
- That LIME explains the CNN precisely. Its local fit is weak (median R² of 0.09 to 0.22).

## Some features in plain words

| Feature | Meaning by its name |
|---|---|
| `frame.len` | Size of the frame |
| `frame.encap_type` | Type of link the frame was captured on |
| `frame.time_delta_displayed` | Time since the previous frame |
| `radiotap.channel.freq` | Wi-Fi channel frequency |
| `radiotap.datarate` | Wi-Fi data rate |
| `radiotap.dbm_antsignal` | Signal strength |
| `udp.srcport`, `udp.dstport` | UDP ports |
| `wlan.fc.retry` | Frame was sent again |
| `wlan.fc.moredata` | More data is waiting |
| `wlan.fcs.bad_checksum` | Frame failed its error check |

*Some columns in the export may be shifted, so treat these meanings as the label's meaning, not as proof.*

## Questions the professor may ask

**What does "dual" mean?**
Two impacts: on the model's decision (MPI) and on the attack's behaviour (FPC).

**Why did you leave out timestamps and IP addresses?**
They describe the capture, not the attack. They would be high in the list without teaching us anything about attacks. They are left out of the ranking only. The models still use them.

**Why K-means?**
It gives a typical value for each kind of attack behaviour. Replacing a feature with that value removes its detail but keeps it realistic.

**Why ten features?**
The paper uses a small list, and ten keeps it easy to read and to attack.

**Why equal weights?**
We had no reason to trust one half more, so each gets 0.5.
