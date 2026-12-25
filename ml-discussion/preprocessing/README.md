# Dataset and preprocessing explained

[Overview](../OVERVIEW.md) · Next: [CNN](../cnn/README.md) · [Random Forest](../random-forest/README.md)

> [!NOTE]
> **In one sentence:** we take labelled network records from three devices, remove duplicates, split them 70/10/20, fill gaps, turn text into numbers, and scale everything using the training rows only.

```mermaid
flowchart LR
    A["Raw file"] --> B["1. Keep rows<br/>that have a label"]
    B --> C["2. Fix label<br/>spelling"]
    C --> D["3. Turn text<br/>into numbers"]
    D --> E["4. Remove<br/>duplicates"]
    E --> F["5. Split<br/>70 / 10 / 20"]
    F --> G["6. Fill missing<br/>values"]
    G --> H["7. Encode<br/>categories"]
    H --> I["8. Scale"]
    I --> J["CNN and<br/>Random Forest"]
    style F fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style J fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

## The dataset: UAV-NIDD

UAV-NIDD is network traffic recorded on a real drone testbed. Each row is one network record. Each row has a label: normal traffic or the name of an attack.

There are three parts, one for each device that was compromised:

| | UAV (UAV1) | Access Point (UAV2) | GCS (UAV3) |
|---|---:|---:|---:|
| What it is | The drone | The Wi-Fi access point | The ground control station |
| Features | 44 | 50 | 84 |
| Classes | 13 | 11 | 10 |
| Labelled rows | 860,652 | 631,356 | 823,632 |
| After removing duplicates | 849,061 | 631,239 | 373,891 |
| **Training rows** | **594,339** | **441,867** | **261,743** |
| **Validation rows** | **83,713** | **63,124** | **37,369** |
| **Test rows** | **169,513** | **126,248** | **74,779** |

- The UAV file has 885,384 rows, but 24,732 have no label, so they can't be used.
- For UAV, another 1,496 rows became identical to rows in an earlier split after scaling and were removed. That is why the three splits add up to 847,565.
- **GCS has two public versions.** The GitHub file has 149,434 rows, 44 features and no De-authentication class. The original Figshare workbook has 823,632 rows and 84 features. **We used the workbook**, because only its class counts match the paper.

## The main difficulty: uneven classes

![Training rows per class](../figures/class-imbalance.png)

*The scale is logarithmic: each step to the right is 10 times more rows.*

- UAV has 135,226 DDoS training rows and only **4** Reconnaissance rows.
- A model could ignore the rare attacks and still look accurate.
- We answer this in two ways: **class weights** during training, and **macro F1** as well as accuracy when we report results.

## Each step, with the code

The code below is from the [UAV CNN file](../cnn/UAV-UAV1/2-uav_round2_cnn.py). AP uses the same functions. GCS has its own version because its file is a workbook with unreliable headers.

### 1 and 2 · Labels

Rows without a label are dropped. Then different spellings of the same attack are merged.

```python
def canonical_label(v):
    k = str(v).strip().lower()
    if k not in LABEL_MAP:
        raise ValueError(f"unknown label {v!r} - add it to LABEL_MAP")
    return LABEL_MAP[k]
```

| In the file | Becomes |
|---|---|
| `bruteforce`, `brute-force` | Brute-Force |
| `reply` | Replay |
| `ewil twin`, `evil` | Evil Twin |
| `reconnassiance`, `reco` | Reconnaissance |

An unknown label stops the program, so nothing is mislabelled silently.

### 3 · Text to numbers

```python
def to_numeric(s):
    if pd.api.types.is_numeric_dtype(s):
        return s.astype(float).replace([np.inf, -np.inf], np.nan)
    s = s.astype("string").str.strip()
    n = pd.to_numeric(s, errors="coerce").astype(float)
    other = s[n.isna() & s.notna()]
    if len(other):
        hexes = other[other.str.fullmatch(r"0[xX][\da-fA-F]{1,16}")]
        n.loc[hexes.index] = hexes.map({v: int(v, 16) for v in hexes.unique()})
        # Only unambiguous unit suffixes. Never extract digits from addresses.
        units = other.str.extract(r"^([-+]?\d+(?:\.\d+)?)\s+(?:bytes?|dBm)$", expand=False).dropna()
        n.loc[units.index] = units.astype(float)
    return n.replace([np.inf, -np.inf], np.nan)
```

- Normal numbers are converted directly.
- Hex values are converted: `0x1A` becomes 26.
- Simple units are removed: `54 bytes` becomes 54.
- Anything else becomes "missing" and is filled later.

A column counts as **numeric** if at least 90% of its values are numbers. Otherwise it is a **category**.

### 4 · Remove duplicates

```python
y=y[~hashes(parsed.assign(label=y)).duplicated()]
parsed=parsed.loc[y.index]
```

A row is removed only if its features **and** its label match an earlier row. If a duplicate stayed, the same record could be in both train and test, and the model would be tested on something it had already seen.

### 5 · Split

| Split | Share | Used for |
|---|---:|---|
| Training | 70% | The model learns from it |
| Validation | 10% | Choosing the best epoch or the best forest |
| Test | 20% | The final score, after training is finished |

- The first rounds used 70/15/15, as the paper's text says. The paper's result tables show about 20% test data, so the final rounds use **70/10/20**.
- The split is made class by class, so rare attacks appear in every part.
- For GCS, rows with identical inputs are kept together, so they always land in the same split.

### 6, 7 and 8 · Fill, encode, scale

```python
@classmethod
def fit(cls, train, cats):
    nums = [c for c in train if c not in cats]
    state = {
        "columns": list(train),
        "numeric": nums,
        "sklearn_version": sklearn.__version__,
        "medians": train[nums].median().fillna(0.0).to_dict(),
        "modes": {},
        "encoders": {},
    }
    for c in cats:
        modes = train[c].mode()
        mode = modes.iloc[0] if len(modes) else "missing"
        state["modes"][c] = mode
        state["encoders"][c] = {
            v: i for i, v in enumerate(sorted(train[c].fillna(mode).unique()))
        }
    obj = cls(state)
    state["scaler"] = StandardScaler().fit(obj.encode(train))
    return obj

def encode(self, parsed):
    s = self.state
    x = parsed[s["numeric"]].fillna(s["medians"])
    for c, enc in s["encoders"].items():
        x[c] = parsed[c].fillna(s["modes"][c]).map(enc).fillna(-1).astype(float)
    return x[s["columns"]]
```

| Step | Method | Example |
|---|---|---|
| Missing number | Training median | gap → 54 |
| Missing category | Most common training value | gap → most common value |
| Category | Integer code, −1 if unseen in training | `A` → 0, `B` → 1 |
| Scale | (value − mean) / standard deviation | mean 100, std 20: 140 → **2.0** |

**Why scale?** One feature can be in the millions and another between 0 and 1. Without scaling, the large one would dominate the CNN.

> [!IMPORTANT]
> The median, the codes, the mean and the standard deviation are all learned from the **training rows only**, then applied to validation and test. Otherwise information from the test set would leak into training.

## What we kept on purpose, and its cost

The final models use **all** features, including identifiers and clocks (frame number, timestamps, IP addresses). We kept them to match the paper's number of inputs.

The cost is that a model can learn *when* or *where* a packet was captured instead of *what* the attack looks like. We tested this on the UAV forest:

| UAV Random Forest | Features | Accuracy | Macro F1 |
|---|---:|---:|---:|
| All features | 44 | 99.9994% | 92.31% |
| Without identifiers and clocks | 25 | **95.86%** | **78.76%** |

## Questions the professor may ask

**Did you balance the classes, for example with SMOTE?**
No. We did not create or delete rows to balance them. We used class weights, so mistakes on rare classes cost more.

**Is there data leakage?**
Nothing is learned from validation or test rows during preprocessing, and no identical feature-and-label record is in two splits. Two risks remain: the split is random, so similar packets from one capture can be in both train and test, and the identifier and clock columns are still inputs.

**Why did you split before scaling?**
So the scaler sees only training rows.

**Why did you remove duplicates?**
A repeated record in both train and test would make the score look better than it is.

**Can some rows never be classified correctly?**
Yes. On AP, 2.9% of the test rows have the same features as a training row with a different label. The best possible accuracy is about 99.56%.

**Did the CNN and the forest get the same data?**
Yes, the same rows, the same features and the same scaling.
