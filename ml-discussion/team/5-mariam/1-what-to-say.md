# 5 · Mariam: The forest on UAV and GCS

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** After **Youssef**, then **Habiba** · **Report sections:** 4.3.1 (RF rows)

## What to say

Use your own words. This is a guide, not a text to read out.

**UAV: why 100% is not real (90 seconds)**

> On the drone data the forest got 100% accuracy after rounding, with only two mistakes in 169,513 rows. We did not trust this, so we checked. The data has columns like time and IP address. They can tell the model when a packet was recorded instead of what the attack looks like. When we removed those 19 columns, accuracy fell to 95.86% and macro F1 to 78.76%.

**GCS: better, with a serious gap (90 seconds)**

> On the ground station the forest got 96.82%, against 90.33% for the best CNN run. But accuracy hides a problem. The test has 264 De-authentication attacks and the forest caught none of them. It called all of them DoS. The reason is likely that the two look almost the same and DoS has far more training rows.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. Choose the forest, then test

```python
print(f"== {s} seed {seed}: clean training", flush=True)
options = {}
for w in [None, "balanced_subsample"]:
    m = fit(tx, ty, w, seed, a.trees)
    options[f1_score(vy, m.predict(vx), average="macro")] = (w, m)
weight, rf = options[max(options)]  # chosen on validation only
pred = rf.predict(x)
clean = dict(accuracy=100 * accuracy_score(y, pred), **pr(y, pred), macro_f1=100 * f1_score(y, pred, average="macro"))
pd.DataFrame(confusion_matrix(y, pred)).to_csv(out / "confusion.csv", index=False)
```

> This is the same code for all three devices. The forest is chosen on validation and then tested once. Line 182 saves the confusion matrix. It shows the 264 De-authentication rows that were called DoS.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 174–182

### 2. Precision and recall for every class

```python
def pr(y, p):
    return dict(macro_precision=100 * precision_score(y, p, average="macro", zero_division=0),
                macro_recall=100 * recall_score(y, p, average="macro", zero_division=0))
```

> `macro` means that every class has the same weight. A class that is never found lowers the score, even if it is small.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 36–38

### 3. The columns we don’t trust

```python
banned = set(pd.read_csv(a.repo / EXCLUDED[s]).excluded_feature)
eligible = [n for n in names if n not in banned]
```

> `banned` is the list of identifier and clock columns. In this script they are left out of the feature ranking only. The forest still uses them.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 171–172

### 4. Extra check: train without those columns

```python
for tag,cols in (('all 44',names),('no identifiers',[n for n in names if n not in ban])):
    X={k:v[cols].to_numpy('float32') for k,v in D.items()};Y={k:v.label.to_numpy() for k,v in D.items()}
    best=None
    for w in (None,'balanced_subsample'):
        t=time.time();m=RandomForestClassifier(100,min_samples_leaf=2,max_samples=.5,class_weight=w,n_jobs=6,random_state=42).fit(X['train'],Y['train'])
        f=f1_score(Y['val'],m.predict(X['val']),average='macro');print(tag,w,'val F1',round(f,5),round(time.time()-t),'s',flush=True)
        if best is None or f>best[0]:best=(f,w,m)
    m=best[2];p=m.predict(X['test']);y=Y['test']
    print(tag,len(cols),'weight',best[1],'TEST acc %.4f F1 %.4f errors %d'%(accuracy_score(y,p)*100,f1_score(y,p,average='macro')*100,(p!=y).sum()))
```

> This is the check behind the 95.86%. It trains the same forest twice: once with all 44 columns and once without the 19 identifier and clock columns. Then it prints both test scores.

A separate check on the UAV data, run on 25 December 2026.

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

![GCS F1 for each class](../../figures/gcs-class-f1.png)

![UAV F1 for each class](../../figures/uav-class-f1.png)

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

## More detail, if you want it

1. [UAV: Random Forest results](../../random-forest/UAV-UAV1/1-round-and-why.md)
2. [GCS: Random Forest results](../../random-forest/GCS-UAV3/1-round-and-why.md)
3. [UAV: Random Forest code explained](../../random-forest/UAV-UAV1/3-code-explained.md), Step 2 and the questions
