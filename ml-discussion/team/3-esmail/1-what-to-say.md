# 3 · Esmail: The CNN on Access Point and GCS

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** After **Omar**, then **Youssef** · **Report sections:** 4.3.1 (CNN rows)

## What to say

Use your own words. This is a guide, not a text to read out.

**Access Point (70 seconds)**

> We used the same CNN and changed only the data. For the access point we chose Round 2, because all 11 class counts in its test set match the paper. It got 95.99% accuracy and 94.63% macro F1. Almost all mistakes are De-authentication predicted as DDoS. When we repeated the training with three other seeds, the average was 94.13%.

**Ground control station (80 seconds)**

> The ground station was the hardest. We needed four rounds. Round 2 matched the paper’s test counts but gave only 68%. In Round 3 the same setup gave 84.5%, so we suspected that the training was unstable. In Round 4 we trained the same model five times. The best run got 90.33% and the average of the three other seeds was 78.55%. We report both.

**Weak point (30 seconds)**

> The CNN confuses Scanning with Reconnaissance, and DoS with De-authentication. Its macro F1 on this device is only 67.36%.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. AP: the new split of Round 2

```python
pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
train,val,test=map(np.sort,(train,val,test))
target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
if y.loc[test].value_counts().reindex(classes).tolist()!=target:
    raise ValueError("Class counts differ from Table 10.")
```

> This is what changed from Round 1. We take 20% for testing instead of 15%. The program stops unless all 11 class counts equal the paper’s Table 10.

[Full file](../../cnn/AP-UAV2/2-ap_round2_cnn.py), lines 474–479

### 2. GCS: match the paper’s test counts

```python
target=dict(zip(['Benign','Bruteforce','DDoS','De-authentication','DoS','Evil Twin','Fake Landing','MITM','Reconnaissance','Scanning'],
                [19,2032,18773,264,41337,12,98,494,2857,8893]))
need=Counter(target)
need.subtract(labels[part==2])
```

> These are the paper’s test counts for the ten classes. `need` is how many rows of each class must still move from validation to test.

[Full file](../../cnn/GCS-UAV3/2-gcs_round4_cnn.py), lines 342–345

### 3. GCS: the five trials of Round 4

```python
PLAN = [("42a",42),("42b",42),("43",43),("44",44),("45",45)]
```

> 42a and 42b use the same seed. 43, 44 and 45 use different seeds. The model and data never change.

[Full file](../../cnn/GCS-UAV3/2-gcs_round4_cnn.py), lines 123–123

### 4. GCS: run each trial from the start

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

> For each trial we train a new model and save it in its own folder. If a trial is already finished, we skip it.

[Full file](../../cnn/GCS-UAV3/2-gcs_round4_cnn.py), lines 517–525

### 5. GCS: training and choosing the epoch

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

> This is the same training that Omar explained. `track` saves the epoch with the lowest weighted validation loss, and training stops after five epochs without improvement.

[Full file](../../cnn/GCS-UAV3/2-gcs_round4_cnn.py), lines 216–233

### 6. GCS: average of the seeds

```python
metrics=["accuracy","macro_f1","dos_recall","deauth_recall"]
summary=table.loc[["43","44","45"],metrics].agg(["mean","std","min","max"])
summary.loc["range"]=summary.loc["max"]-summary.loc["min"]
summary.to_csv(out/"across_seeds.csv")
```

> We take trials 43, 44 and 45 and calculate the mean and the spread. This gives the 78.55% average.

[Full file](../../cnn/GCS-UAV3/2-gcs_round4_cnn.py), lines 419–422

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

![GCS confusion matrices](../../figures/gcs-confusion.png)

![AP confusion matrices](../../figures/ap-confusion.png)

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

## More detail, if you want it

1. [AP: which round and why](../../cnn/AP-UAV2/1-round-and-why.md)
2. [GCS: which round and why](../../cnn/GCS-UAV3/1-round-and-why.md)
3. [GCS: CNN code explained](../../cnn/GCS-UAV3/3-code-explained.md), Steps 1, 2 and 7
4. [AP: CNN code explained](../../cnn/AP-UAV2/3-code-explained.md), Steps 2 and 5
