# 2 · Omar: How the CNN works, and the CNN on UAV

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** After **Mohamed**, then **Esmail** · **Report sections:** 4.2.3, 4.2.4

## What to say

Use your own words. This is a guide, not a text to read out.

**How the CNN works (90 seconds)**

> A CNN is a neural network that looks for patterns with small filters. In our case the filters slide across the columns of one network record. We have three blocks with 64, 128 and 256 filters. Each block has a convolution, ReLU, batch normalization and max pooling. Then two dense layers combine the patterns, and the last layer gives one score for each class. The highest score wins.

**How it learns (40 seconds)**

> The model predicts a batch of 2,048 rows, measures the error and corrects its weights. After every epoch we check the validation loss and save the best model. If five epochs pass without improvement, we stop. Rare classes get a higher weight in the loss.

**Result on UAV (50 seconds)**

> For the drone we chose Round 2, because its test set is almost the same size as the paper’s. It got 96.28% accuracy and 85.97% macro F1, very close to the paper’s 96% and 86%. Most mistakes are MITM records predicted as Fake Landing.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. Build the CNN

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

> The loop makes three blocks with 64, 128 and 256 filters. Each block is Conv, ReLU, BatchNorm and MaxPool. Then Flatten, two dense layers with 30% dropout, and one output for each class.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 272–295

### 2. Class weights and optimizer

```python
net = model(len(names), len(classes)).to(device)
weights = torch.bincount(y).float().reciprocal()
loss = nn.CrossEntropyLoss(weight=weights.to(device))
opt = torch.optim.Adam(net.parameters(), lr=0.001)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
```

> The weight of a class is 1 divided by its number of rows, so mistakes on rare attacks cost more. Adam updates the weights. The scheduler lowers the learning rate when the loss stops improving.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 377–381

### 3. Train one epoch

```python
for epoch in range(1, epochs + 1):
    net.train()
    for idx in torch.randperm(len(x)).split(batch):
        opt.zero_grad()
        loss(net(x[idx].to(device)), y[idx].to(device)).backward()
        opt.step()
    logits = predict(net, vx, device)
    value = nn.functional.cross_entropy(logits, vy, weight=weights).item()
```

> Shuffle the rows and take 2,048 at a time. Clear the old gradients, predict, measure the loss, go backwards and update. Then measure the loss on the validation rows.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 384–391

### 4. Save the best and stop early

```python
scheduler.step(value)
if value < best:
    best, best_epoch = value, epoch
    torch.save(net.state_dict(), out / "best.pt")
if epoch - best_epoch >= patience:
    break
```

> If the validation loss is the lowest so far, save the model. If five epochs pass without improvement, stop.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 403–408

### 5. Test

```python
net.load_state_dict(torch.load(out / "best.pt", map_location=device, weights_only=True))
pred = predict(net, tx, device).argmax(1).numpy()
report = classification_report(
    ty.numpy(), pred, target_names=classes, output_dict=True, zero_division=0
)
```

> Load the best model, predict the test rows and compare with the real labels.

[Full file](../../cnn/UAV-UAV1/2-uav_round2_cnn.py), lines 409–413

## Numbers to know by heart

| What | Value |
|---|---:|
| UAV accuracy (paper) | 96.28% (96%) |
| UAV macro F1 (paper) | 85.97% (86%) |
| Filters | 64 → 128 → 256 |
| Trainable parameters | 914,957 |
| Best epoch / stopped at | 4 / 9 |
| MITM predicted as Fake Landing | 4,992 of 6,300 errors |

## Show this

![UAV confusion matrices](../../figures/uav-confusion.png)

![Training curves](../../figures/cnn-training.png)

## Questions you may get

<details>
<summary><b>Round 1 scored higher. Why use Round 2?</b></summary>

Round 1 got 96.63% and 95.27%, but on a smaller test set of 15%. The paper’s table shows about 20%. We wanted a fair comparison, not the highest number.
</details>

<details>
<summary><b>Why did macro F1 drop from 95% to 86%?</b></summary>

Mostly because of one row. Reconnaissance has a single test row. Round 1 got it right and Round 2 got it wrong, which costs 7.69 points.
</details>

<details>
<summary><b>Why a CNN for table data?</b></summary>

It is the paper’s model and we were reproducing it. The column order affects what the filters see, which is a real limit. That is one reason we compare it with Random Forest.
</details>

<details>
<summary><b>What do ReLU, pooling and dropout do?</b></summary>

ReLU turns negative values into zero. Pooling keeps the larger of every two values. Dropout switches off 30% of the dense neurons during training to reduce overfitting.
</details>

<details>
<summary><b>Why no softmax?</b></summary>

PyTorch’s loss function applies it internally.
</details>

> [!WARNING]
> **Don't say:** that Round 2 was the best score. It was the fairest comparison with the paper.

## Hand over

> "The same CNN was trained again for the other two devices. Esmail will show what happened there."

## More detail, if you want it

1. [UAV: CNN code explained](../../cnn/UAV-UAV1/3-code-explained.md): layers, training loop, test
2. [UAV: which round and why](../../cnn/UAV-UAV1/1-round-and-why.md)
3. [CNN overview](../../cnn/README.md)
