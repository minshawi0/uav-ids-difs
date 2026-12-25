# GCS (UAV3-IDS) · CNN code explained

[Overview](../../OVERVIEW.md) · [Which round and why](1-round-and-why.md) · [The code](2-gcs_round4_cnn.py) · [Preprocessing in detail](../../preprocessing/README.md)

> [!NOTE]
> **In one sentence:** rebuild the Round 2 split, train the same CNN five times from scratch, and keep trial 42a.
> Every code block below is copied from [2-gcs_round4_cnn.py](2-gcs_round4_cnn.py), and the line numbers refer to that file.

| Used run | Features | Classes | Train | Validation | Test | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Round 4, trial 42a | 84 | 10 | 261,743 | 37,369 | 74,779 | **90.33%** | **67.36%** |

```mermaid
flowchart LR
    A["Raw records<br/>823,632"] --> B["Remove duplicates<br/>373,891"]
    B --> C["Split<br/>70 / 10 / 20"]
    C --> D["Fill, encode, scale<br/>fitted on train only"]
    D --> E["Train the CNN<br/>up to 20 epochs"]
    E --> F["Keep the best epoch<br/>epoch 8"]
    F --> G["Test once<br/>90.33%"]
    style C fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style E fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style G fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

## Step 1 · Load and clean

**Where:** `read_inputs`, lines 248–283.

The data is the original Figshare workbook, read row by row. We could not use the smaller GitHub file: it has 44 features and no De-authentication class, so it can't reproduce the paper.

```python
key=hashlib.sha256(b'|'.join(cells)).digest()
if key in seen: continue
seen.add(key)
```

- Every row, **including its label**, is turned into a SHA-256 fingerprint.
- If the fingerprint was seen before, the row is skipped.
- 823,632 rows become **373,891**. All ten class counts then match the paper's Table 6 (checked on line 292).

**Why are the columns called `field_01` to `field_84`?** The workbook's headers look shifted. For example, columns A and C contain addresses. We use the column position instead of trusting the printed name.

## Step 2 · Split and preprocess

**Where:** `prepare`, lines 290–399.

```python
group=hashes(raw)
_,first,inv=np.unique(group,return_index=True,return_inverse=True)
tr,other=train_test_split(np.arange(len(first)),test_size=.30,random_state=42,stratify=y[first])
va,te=train_test_split(other,test_size=.5,random_state=42,stratify=y[first[other]])
part=np.zeros(len(first),dtype=int)
part[va]=1
part[te]=2
part=part[inv.ravel()]
```

- Rows with identical inputs are put in one **group**.
- Whole groups are split 70/15/15, so the same input can never be in both train and test.

```python
for j in (0,2):
    known=sorted({strings[int(k)] for k in raw[train,j]})
    codes[names[j]]=known
    lookup={s:i for i,s in enumerate(known)}
    x[:,j]=np.array([lookup.get(s,-1) for s in strings])[raw[:,j].astype(int)]
med=np.nanmedian(x[train],axis=0)
idx=np.where(np.isnan(x))
x[idx]=med[idx[1]]
scaler=StandardScaler().fit(x[train])
z=scaler.transform(x).astype('float32')
z[z==0]=0
```

| Line | What it does | Why |
|---|---|---|
| 316–320 | Turns the two address columns into integer codes learned from training rows. Unknown addresses become −1 | A network needs numbers |
| 321–323 | Fills missing numbers with the **training** median | No information from test rows |
| 324 | Fits `StandardScaler` on **training rows only** | Same reason |
| 325 | Applies the same scaling to all rows | All splits share one scale |

After scaling, lines 327–330 look for identical rows again and repeat the process if any cross between splits. Then lines 342–369 move validation rows into the test set until every class count matches the paper's Table 11. That gives about 70/10/20.

## Step 3 · The CNN

**Where:** `model`, lines 53–76.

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

One record enters as a single row of 84 numbers. The filters slide across the **columns of that one record**, not across time.

```mermaid
flowchart LR
    I["Input<br/>1 × 84"] --> C1["Block 1<br/>64 filters<br/>64 × 42"]
    C1 --> C2["Block 2<br/>128 filters<br/>128 × 21"]
    C2 --> C3["Block 3<br/>256 filters<br/>256 × 10"]
    C3 --> F["Flatten<br/>2,560"]
    F --> D1["Dense<br/>512"]
    D1 --> D2["Dense<br/>256"]
    D2 --> O["Output<br/>10 classes"]
    style I fill:#eeeeee,stroke:#898781,color:#0b0b0b
    style C1 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style C2 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style C3 fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style O fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

Each block is **Conv → ReLU → BatchNorm → MaxPool**.

| Layer | Output size | Trainable values | What it does |
|---|---:|---:|---|
| Input | 1 × 84 | 0 | One network record |
| Conv1d 64 | 64 × 84 | 256 | 64 filters, each reading 3 neighbouring columns |
| BatchNorm | 64 × 84 | 128 | Keeps the values in a stable range |
| MaxPool 2 | 64 × 42 | 0 | Keeps the larger of every two values |
| Conv1d 128 | 128 × 42 | 24,704 | Combines the first patterns |
| BatchNorm | 128 × 42 | 256 | Same as above |
| MaxPool 2 | 128 × 21 | 0 | Halves the length again |
| Conv1d 256 | 256 × 21 | 98,560 | More complex patterns |
| BatchNorm | 256 × 21 | 512 | Same as above |
| MaxPool 2 | 256 × 10 | 0 | Halves the length again |
| Flatten | 2,560 | 0 | 256 × 10 values in one long vector |
| Dense 512 | 512 | 1,311,232 | Combines all patterns |
| Dense 256 | 256 | 131,328 | Compresses them |
| Output | 10 | 2,570 | One score per class, highest wins |
| **Total** | | **1,569,546** | |

### What each part means

<details open>
<summary><b>Convolution</b>: a small window that looks for a pattern</summary>

A filter holds 3 weights and a bias. It multiplies them by 3 neighbouring values, adds the results, then moves one step.

Example with weights `[1, 0, −1]` and values `[2, 5, 1]`: 2×1 + 5×0 + 1×(−1) = **1**.

The network learns the weights by itself. `padding=1` adds a zero at each end, so the length stays 84.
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

From every two values it keeps the larger one: `[1, 4, 2, 3]` becomes `[4, 3]`. The length halves: 84 → 42 → 21 → 10.
</details>

<details open>
<summary><b>Dense layers and Dropout</b>: make the decision</summary>

Dense layers connect every value to every neuron and combine the patterns. Dropout switches off 30% of these neurons at random during training, so the network can't depend on a few of them. It is off during testing.
</details>

**Why is there no softmax layer?** PyTorch's `CrossEntropyLoss` applies it internally. At test time we only need the highest score, and softmax does not change which one is highest.

## Step 4 · Training setup

**Where:** lines 176 and 210–213.

```python
weights = torch.bincount(y).float().reciprocal()
loss = nn.CrossEntropyLoss(weight=weights.to(device))
opt = torch.optim.Adam(net.parameters(), lr=0.001)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
```

| Line | Meaning |
|---|---|
| 176 | `torch.manual_seed` fixes the random starting weights and the row order |
| 210 | Class weight = 1 / number of training rows in that class |
| 211 | Mistakes on rare classes cost more |
| 212 | Adam updates the weights. The step size (learning rate) is 0.001 |
| 213 | If the validation loss does not improve for more than 3 epochs, the learning rate is divided by 10 |

**Why weights?** De-authentication has 925 training rows and DoS has 144,681. Without weights the model could ignore De-authentication and still look accurate. With them, one De-authentication row counts 156 times more than one DoS row.

| Setting (paper's Table 8) | Value |
|---|---:|
| Maximum epochs | 20 |
| Batch size | 2,048 |
| Weight updates per epoch | 128 |
| Learning rate | 0.001 |
| Dropout | 0.3 |
| Early-stopping patience | 5 |

## Step 5 · Training loop

**Where:** lines 216–233.

```python
for epoch in range(1, epochs + 1):
    net.train()
    for idx in torch.randperm(len(x)).split(batch):
        opt.zero_grad()
        loss(net(x[idx].to(device)), y[idx].to(device)).backward()
        opt.step()
    logits = predict(net, vx, device)
    value = nn.functional.cross_entropy(logits, vy, weight=weights).item()
    metrics = dict(weighted_loss=value,
                   ordinary_loss=nn.functional.cross_entropy(logits,vy).item(),
                   accuracy=float((logits.argmax(1)==vy).double().mean()))
    history.append(dict(epoch=epoch,**metrics))
    pd.DataFrame(history).to_csv(out/"learning.csv",index=False)
    print(f"Epoch {epoch}/{epochs}  weighted loss {value:.5f}  ordinary loss {metrics['ordinary_loss']:.5f}  accuracy {metrics['accuracy']:.2%}",flush=True)
    scheduler.step(value)
    track(net,out,best,epoch,metrics)
    if epoch-best["A"]["epoch"]>=patience:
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

**In this run:** lowest validation loss **0.356 at epoch 8**, stopped at epoch 13. The curve is unstable. Validation accuracy is 90.7% at epoch 8 and 60.8% at epoch 9. This is why we repeated the training five times.

![Training curves of the three selected CNNs](../../figures/cnn-training.png)

## Step 6 · Test

**Where:** `compare`, lines 139–164.

```python
net.load_state_dict(torch.load(folder/"best.pt", map_location=device, weights_only=True))
for split, (features, truth) in zip(("validation","test"), data):
    pred = predict(net, features, device).argmax(1).numpy()
    actual = truth.numpy()
    report = classification_report(actual, pred, target_names=classes, output_dict=True, zero_division=0)
```

1. Load the weights of the **best** epoch, not the last one.
2. Predict every test row. `argmax(1)` picks the class with the highest score.
3. Compare with the real labels and save precision, recall, F1 and the confusion matrix.

The saved epoch is fixed before any test prediction is made (lines 234–239).

**Result:** 90.33% accuracy and 67.36% macro F1 on 74,779 rows. The two big errors are **Scanning predicted as Reconnaissance** (4,177 rows) and **DoS predicted as De-authentication** (2,704 rows).

![Confusion matrices](../../figures/gcs-confusion.png)

*How to read it: each row is a real class, each column is what the model said. A perfect model has 100 on the diagonal and nothing else.*

## Step 7 · Five trials (new in Round 4)

```python
PLAN = [("42a",42),("42b",42),("43",43),("44",44),("45",45)]
```

```python
for tag,seed in PLAN:
    dest=out/tag
    if dest.exists():
        print("Already completed",tag)
        continue
    print("Starting trial",tag,"with training seed",seed,flush=True)
    tmp=root/("trial-"+uuid.uuid4().hex)
    run(root,tmp,seed)
    tmp.rename(dest)
```

- Each trial trains from scratch on the same data.
- 42a and 42b use the **same** seed. 43, 44 and 45 use different ones.
- `summarize` (line 401) compares 42a with 42b, then gives the mean and spread of seeds 43–45.

| Trial | Accuracy | Macro F1 |
|---|---:|---:|
| **42a (used)** | **90.33%** | **67.36%** |
| 42b | 63.59% | 61.50% |
| 43 | 79.14% | 65.20% |
| 44 | 81.03% | 66.94% |
| 45 | 75.50% | 63.59% |

42a and 42b started with identical weights but ended 26.74 points apart. The seed was fixed, but deterministic GPU mode was off. The logs do not prove that this was the cause.

## Questions about this code

**Why didn't the fixed seed give the same result twice?**
A seed fixes the starting weights and the row order. Some GPU operations can still give slightly different results, and here the runs moved apart from epoch 1.

**Which number should we quote?**
Both: 90.33% is the best run and 78.55% is the average of seeds 43–45.

**What is the difference between validation and test?**
Validation is checked after every epoch to choose the best epoch, lower the learning rate and stop early. Test measures the final result.

**Does the column order matter?**
Yes. A filter reads neighbouring columns, so another order would change what it sees. The column order has no real meaning in this data, which is a limit of using a CNN here.

## What to remember

- The model, data and settings are the same as Round 3, rule A. **Round 4 only repeats the training.**
- 42a is not a better algorithm. It is the best result of the same algorithm.
- Everything learned from data (median, codes, scaler, weights) uses **training rows only**.
- The saved model is the epoch with the lowest **weighted validation loss**.
