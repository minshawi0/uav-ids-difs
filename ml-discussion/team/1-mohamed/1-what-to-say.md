# 1 · Mohamed: Opening, dataset and preprocessing

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** You go **first**, then **Omar** · **Report sections:** 4.1, 4.2.1, 4.2.2

## What to say

Use your own words. This is a guide, not a text to read out.

**Opening (30 seconds)**

> Our project detects attacks on drone networks. We reproduced a 2026 paper called DIFS. We trained a CNN, compared it with Random Forest, found the features that matter most, then attacked both models to see how strong they are.

**The dataset (60 seconds)**

> The dataset is UAV-NIDD, recorded on a real drone testbed. It has three parts: the drone, the access point and the ground control station. Each row is a network record with a label, either normal or an attack. The classes are very uneven. For the drone, training has 135,226 DDoS rows and only 4 Reconnaissance rows.

**Preprocessing (80 seconds)**

> First we kept only labelled rows and fixed the spelling of the labels. Then we turned text into numbers and removed duplicates. After that we split the data: 70% training, 10% validation and 20% testing. Finally we filled the gaps, encoded the categories and scaled the values. Everything was learned from the training rows only, so no information from the test leaked in.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. Fix the label names

```python
def canonical_label(v):
    k = str(v).strip().lower()
    if k not in LABEL_MAP:
        raise ValueError(f"unknown label {v!r} - add it to LABEL_MAP")
    return LABEL_MAP[k]
```

> The same attack is written in different ways in the file, for example "ewil twin". This gives each attack one name. An unknown name stops the program.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 204–208

### 2. Turn text into numbers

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

> Models need numbers. Normal text becomes a number, `0x1A` becomes 26 and `54 bytes` becomes 54. Anything else is marked as missing.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 70–82

### 3. Remove duplicates

```python
y=raw.pop("Label").dropna().map(canonical_label)
parsed, log, cats=parse_all(raw.loc[y.index],True)
y=y[~hashes(parsed.assign(label=y)).duplicated()]
parsed=parsed.loc[y.index]
```

> We drop rows without a label. Then we drop a row if its features and its label are the same as an earlier row, so the same record can’t be in both training and test.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 481–484

### 4. Split 70/10/20

```python
pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
train,val,test=map(np.sort,(train,val,test))
target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
if y.loc[test].value_counts().reindex(classes).tolist()!=target:
    raise ValueError("Class counts differ from Table 10.")
```

> This is the access point version. First we take 20% for testing, then 10% for validation. `stratify` keeps the share of each class. The last lines check that the test counts equal the paper’s table.

[Full file](../../cnn/AP-UAV2/2-ap_round2_cnn.py), lines 474–479

### 5. Learn from training rows only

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
```

> `fit` receives only the training rows. It learns the median, the most common category, the category codes and the scaler.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 123–143

### 6. Fill, encode and scale

```python
def encode(self, parsed):
    s = self.state
    x = parsed[s["numeric"]].fillna(s["medians"])
    for c, enc in s["encoders"].items():
        x[c] = parsed[c].fillna(s["modes"][c]).map(enc).fillna(-1).astype(float)
    return x[s["columns"]]

def standardize(self, parsed):
    z = self.state["scaler"].transform(self.encode(parsed)).astype("float32")
    if not np.isfinite(z).all():
        raise ValueError("non-finite model input")
    return pd.DataFrame(z, index=parsed.index, columns=self.state["columns"])
```

> Here we apply what we learned: fill the gaps, turn categories into codes (−1 if new) and scale each column.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 145–156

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

![Training rows per class](../../figures/class-imbalance.png)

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

## More detail, if you want it

1. [Dataset and preprocessing explained](../../preprocessing/README.md): your main page
2. [Overview](../../OVERVIEW.md): you open the discussion, so know the whole order
