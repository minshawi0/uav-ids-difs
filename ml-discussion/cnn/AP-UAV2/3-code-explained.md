# Access Point (UAV2-IDS) · CNN code explained

[Overview](../../OVERVIEW.md) · [Which round and why](1-round-and-why.md) · [The code](2-ap_round2_cnn.py) · [Preprocessing in detail](../../preprocessing/README.md)

> [!NOTE]
> **In one sentence:** clean the data, split it 70/10/20, train the CNN, keep the epoch with the lowest validation loss, and test it once.
> Every code block below is copied from [2-ap_round2_cnn.py](2-ap_round2_cnn.py), and the line numbers refer to that file.

| Used run | Features | Classes | Train | Validation | Test | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Round 2 | 50 | 11 | 441,867 | 63,124 | 126,248 | **95.99%** | **94.63%** |

```mermaid
flowchart LR
    A["Raw records<br/>631,356"] --> B["Remove duplicates<br/>631,239"]
    B --> C["Split<br/>70 / 10 / 20"]
    C --> D["Fill, encode, scale<br/>fitted on train only"]
    D --> E["Train the CNN<br/>up to 20 epochs"]
    E --> F["Keep the best epoch<br/>epoch 1"]
    F --> G["Test once<br/>95.99%"]
    style C fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style E fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style G fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

## Step 1 · Load and clean

**Where:** lines 455–473, with helpers on lines 70–112 and 204–208.

```python
raw=read_csv(raw_file)
y=raw.pop("Normal").dropna().map(canonical_label)
parsed, log, cats=parse_all(raw.loc[y.index],True)
y=y[~hashes(parsed.assign(label=y)).duplicated()]
parsed=parsed.loc[y.index]
```

| Step | What it does | Example |
|---|---|---|
| Check the file | Compares its SHA-256 with the expected one, so everyone uses the same data | |
| `canonical_label` | Merges spelling variants of a label | "ewil twin" → "Evil Twin" |
| `to_numeric` | Turns text into numbers | `0x00` → 0 |
| `parse_all` | Treats a column as numeric if at least 90% of its values are numbers. Otherwise it is a category | `wlan.seq`, `ip.proto` and `ip.ttl` |
| `duplicated()` | Drops rows with the same features **and** the same label | 631,356 → **631,239** rows |

`keep_ids=True` (the `True` on line 468) keeps all 50 features, **including identifiers and timestamps**. This is a limit we admit openly.

## Step 2 · Split and preprocess

**Where:** lines 474–499. **This is the part that changed from Round 1.**

```python
pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
train,val,test=map(np.sort,(train,val,test))
target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
if y.loc[test].value_counts().reindex(classes).tolist()!=target:
    raise ValueError("Class counts differ from Table 10.")
```

- Line 474 takes 20% for testing. `stratify=y` keeps each class at the same share in every split.
- Line 475 takes 63,124 of the remaining rows (10% of the total) for validation.
- Lines 477–479 stop the program unless all 11 test counts equal the paper's Table 10.
- Lines 492–494 stop it if an identical record appears in two splits.

### The preprocessing

**Where:** `Preprocessor`, lines 115–169.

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

| Problem | Solution |
|---|---|
| Missing number | The column's median |
| Missing category | The most common value |
| Text category | An integer code. A category not seen in training becomes −1 |
| Different scales | `StandardScaler`: mean 0, standard deviation 1 |

**All four are learned from training rows only.** If the scaler saw the test rows, information from the test would leak into training.

## Step 3 · The CNN

**Where:** `model`, lines 272–295.

```python
def model(width, n):
    layers = []
    channels = 1
    for filters in (64, 128, 256):
        layers.extend(
            [
                nn.Conv1d(channels, filters, 3, padding=1),
                nn.ReLU(),
                nn.BatchNorm1d(filters),
                nn.MaxPool1d(2),
            ]
        )
        channels = filters
    return nn.Sequential(
        *layers,
        nn.Flatten(),
        nn.Linear(256 * (width // 8), 512),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(512, 256),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(256, n),
    )
```

One record enters as a single row of 50 numbers. The filters slide across the **columns of that one record**, not across time.

```mermaid
flowchart LR
    I["Input<br/>1 × 50"] --> C1["Block 1<br/>64 filters<br/>64 × 25"]
    C1 --> C2["Block 2<br/>128 filters<br/>128 × 12"]
    C2 --> C3["Block 3<br/>256 filters<br/>256 × 6"]
    C3 --> F["Flatten<br/>1,536"]
    F --> D1["Dense<br/>512"]
    D1 --> D2["Dense<br/>256"]
    D2 --> O["Output<br/>11 classes"]
    style I fill:#eeeeee,stroke:#898781,color:#0b0b0b
    style C1 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style C2 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style C3 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style O fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

Each block is **Conv → ReLU → BatchNorm → MaxPool**.

| Layer | Output size | Trainable values | What it does |
|---|---:|---:|---|
| Input | 1 × 50 | 0 | One network record |
| Conv1d 64 | 64 × 50 | 256 | 64 filters, each reading 3 neighbouring columns |
| BatchNorm | 64 × 50 | 128 | Keeps the values in a stable range |
| MaxPool 2 | 64 × 25 | 0 | Keeps the larger of every two values |
| Conv1d 128 | 128 × 25 | 24,704 | Combines the first patterns |
| BatchNorm | 128 × 25 | 256 | Same as above |
| MaxPool 2 | 128 × 12 | 0 | Halves the length again |
| Conv1d 256 | 256 × 12 | 98,560 | More complex patterns |
| BatchNorm | 256 × 12 | 512 | Same as above |
| MaxPool 2 | 256 × 6 | 0 | Halves the length again |
| Flatten | 1,536 | 0 | 256 × 6 values in one long vector |
| Dense 512 | 512 | 786,944 | Combines all patterns |
| Dense 256 | 256 | 131,328 | Compresses them |
| Output | 11 | 2,827 | One score per class, highest wins |
| **Total** | | **1,045,515** | |

### What each part means

<details open>
<summary><b>Convolution</b>: a small window that looks for a pattern</summary>

A filter holds 3 weights and a bias. It multiplies them by 3 neighbouring values, adds the results, then moves one step.

Example with weights `[1, 0, −1]` and values `[2, 5, 1]`: 2×1 + 5×0 + 1×(−1) = **1**.

The network learns the weights by itself. `padding=1` adds a zero at each end, so the length stays 50.
</details>

<details open>
<summary><b>ReLU</b>: negative values become zero</summary>

`ReLU(−3) = 0` and `ReLU(2) = 2`. Without it, stacked layers would act like one simple linear layer and could not learn complex patterns.
</details>

<details open>
<summary><b>BatchNorm</b>: keeps values in a stable range</summary>

It rescales each filter's output using the current batch. This makes training faster and steadier.
</details>

<details open>
<summary><b>MaxPool</b>: keeps the strongest signal</summary>

From every two values it keeps the larger one: `[1, 4, 2, 3]` becomes `[4, 3]`. The length halves: 50 → 25 → 12 → 6.
</details>

<details open>
<summary><b>Dense layers and Dropout</b>: make the decision</summary>

Dense layers connect every value to every neuron and combine the patterns. Dropout switches off 30% of these neurons at random during training, so the network can't depend on a few of them. It is off during testing.
</details>

**Why is there no softmax layer?** PyTorch's `CrossEntropyLoss` applies it internally. At test time we only need the highest score, and softmax does not change which one is highest.

## Step 4 · Training setup

**Where:** lines 351 and 378–381.

```python
weights = torch.bincount(y).float().reciprocal()
loss = nn.CrossEntropyLoss(weight=weights.to(device))
opt = torch.optim.Adam(net.parameters(), lr=0.001)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
```

| Line | Meaning |
|---|---|
| 351 | `torch.manual_seed` fixes the random starting weights and the row order |
| 378 | Class weight = 1 / number of training rows in that class |
| 379 | Mistakes on rare classes cost more |
| 380 | Adam updates the weights. The step size (learning rate) is 0.001 |
| 381 | If the validation loss does not improve for more than 3 epochs, the learning rate is divided by 10 |

**Why weights?** Reconnaissance has 14 training rows and Brute-Force has 120,756. Without weights the model could ignore Reconnaissance and still look accurate. With them, one Reconnaissance row counts about 8,600 times more than one Brute-Force row.

| Setting (paper's Table 8) | Value |
|---|---:|
| Maximum epochs | 20 |
| Batch size | 2,048 |
| Weight updates per epoch | 216 |
| Learning rate | 0.001 |
| Dropout | 0.3 |
| Early-stopping patience | 5 |

## Step 5 · Training loop

**Where:** lines 384–408.

```python
for epoch in range(1, epochs + 1):
    net.train()
    for idx in torch.randperm(len(x)).split(batch):
        opt.zero_grad()
        loss(net(x[idx].to(device)), y[idx].to(device)).backward()
        opt.step()
    logits = predict(net, vx, device)
    value = nn.functional.cross_entropy(logits, vy, weight=weights).item()
    if not np.isfinite(value):
        raise ArithmeticError("Invalid validation loss")
    history.append(
        {
            "epoch": epoch,
            "val_loss": value,
            "val_accuracy": float((logits.argmax(1) == vy).float().mean()),
        }
    )
    pd.DataFrame(history).to_csv(out / "learning.csv", index=False)
    print(f"Epoch {epoch}/{epochs}  validation loss {value:.5f}", flush=True)
    scheduler.step(value)
    if value < best:
        best, best_epoch = value, epoch
        torch.save(net.state_dict(), out / "best.pt")
    if epoch - best_epoch >= patience:
        break
```

```mermaid
flowchart TD
    A["Shuffle the training rows<br/>batches of 2,048"] --> B["Predict"]
    B --> C["Measure the weighted loss"]
    C --> D["Backpropagate<br/>find how each weight caused the error"]
    D --> E["Adam updates the weights"]
    E --> F{"All batches done?"}
    F -- "No" --> B
    F -- "Yes" --> G["Measure the validation loss"]
    G --> H{"Lowest so far?"}
    H -- "Yes" --> I["Save the model"]
    H -- "No" --> J{"5 epochs without<br/>improvement?"}
    I --> A
    J -- "No" --> A
    J -- "Yes" --> K["Stop"]
    style I fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
    style K fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
```

*Training also stops after 20 epochs.*

- `opt.zero_grad()` clears the gradients of the previous batch. PyTorch adds them up otherwise.
- `loss(...).backward()` is backpropagation.
- `opt.step()` changes the weights.
- The validation rows are only used for measuring. The model never learns from them.

**In this run:** lowest validation loss **0.053 at epoch 1**, stopped at epoch 6. The first epoch has the lowest loss. Later the loss jumps while accuracy stays between 94.8% and 96.0%. The likely reason is Reconnaissance: only 2 validation rows, but a very large weight, so one confident mistake there can raise the loss sharply. We did not test this directly.

![Training curves of the three selected CNNs](../../figures/cnn-training.png)

## Step 6 · Test

**Where:** lines 409–447.

```python
net.load_state_dict(torch.load(out / "best.pt", map_location=device, weights_only=True))
pred = predict(net, tx, device).argmax(1).numpy()
report = classification_report(
    ty.numpy(), pred, target_names=classes, output_dict=True, zero_division=0
)
```

1. Load the weights of the **best** epoch, not the last one.
2. Predict every test row. `argmax(1)` picks the class with the highest score.
3. Compare with the real labels and save precision, recall, F1 and the confusion matrix.

The test set is used once, after training has finished.

**Result:** 95.99% accuracy and 94.63% macro F1 on 126,248 rows. 95% of the errors are **De-authentication predicted as DDoS** (4,823 rows).

![Confusion matrices](../../figures/ap-confusion.png)

*How to read it: each row is a real class, each column is what the model said. A perfect model has 100 on the diagonal and nothing else.*

## Questions about this code

**Is one epoch enough to train a network?**
One epoch here is 216 weight updates on 441,867 rows. Accuracy was already 96% and did not rise later.

**Can this model reach 100%?**
No. 2.9% of the test rows have the same features as a training row with a different label. The ceiling is about 99.56%.

**What is the difference between validation and test?**
Validation is checked after every epoch to choose the best epoch, lower the learning rate and stop early. Test measures the final result.

**Does the column order matter?**
Yes. A filter reads neighbouring columns, so another order would change what it sees. The column order has no real meaning in this data, which is a limit of using a CNN here.

## What to remember

- The model and settings are the same as Round 1. **Only the split changed.**
- Round 3 uses this code with training seeds 43, 44 and 45.
- Everything learned from data (median, codes, scaler, weights) uses **training rows only**.
- The saved model is the epoch with the lowest **weighted validation loss**.
