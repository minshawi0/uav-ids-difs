# Access Point (UAV2-IDS) · Random Forest code explained

[Overview](../../OVERVIEW.md) · [Results and why](1-round-and-why.md) · [The code](2-ap_random_forest.py) · [DIFS in detail](../../difs/README.md) · [Attacks in detail](../../attacks/README.md)

> [!NOTE]
> **In one sentence:** train 100 decision trees on the CNN's data, rank the features, attack the forest, retrain it on the attacks, and compare it with the CNN.
> One script handles all three devices, so the same code is in each folder. This device is selected with `--scenarios AP`.

| Features | Classes | Train | Test | Accuracy | Macro F1 | CNN accuracy | CNN macro F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 11 | 441,867 | 126,248 | **97.45%** | **97.53%** | 95.99% | 94.63% |

```mermaid
flowchart LR
    A["CNN's prepared data<br/>441,867 train rows"] --> B["Train 2 forests<br/>with and without<br/>class weights"]
    B --> C["Keep the better one<br/>on validation"]
    C --> D["Clean test<br/>97.45%"]
    C --> E["DIFS<br/>top 10 features"]
    E --> F["FGSM and BIM<br/>attacks"]
    F --> G["Retrain on<br/>clean + attacked"]
    G --> H["Test again"]
    style B fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
    style D fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
    style H fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

## The idea of a Random Forest

A **decision tree** asks yes/no questions until it reaches an answer. This is a simplified example, not a tree from our model:

```mermaid
flowchart TD
    A{"frame.len above 0.4?"} -- "Yes" --> B{"udp.dstport above 1.1?"}
    A -- "No" --> C{"signal strength above 0.2?"}
    B -- "Yes" --> D["UDP Flooding"]
    B -- "No" --> E["MITM"]
    C -- "Yes" --> F["Normal"]
    C -- "No" --> G["Scanning"]
```

One tree can easily memorise the training data. A forest trains **100 different trees** and averages their answers, so the mistakes of single trees tend to cancel out.

The trees differ for two reasons:
1. Each tree gets its own random sample of rows.
2. At each question, a tree may only choose from a random group of features. The scikit-learn default is the square root of the feature count, which is 7 of the 50 here.

## Step 1 · Load the data

**Where:** `scenario`, lines 154–172.

```python
with np.load(pk / "training-cohorts.npz") as d:
    tx, ty, vx, vy = (d[k] for k in ["train_x", "train_y", "val_x", "val_y"])
with np.load(pk / "test-cohort.npz") as d:
    x, y = d["x"], d["y"]
tx, vx, x = (v.astype(np.float32) for v in (tx, vx, x))
ty, vy, y = (v.astype(np.int64) for v in (ty, vy, y))
```

- These are the **same train, validation and test rows as the CNN**, already cleaned and scaled. That makes the comparison fair.
- Lines 171–172 list the identifier and clock columns that are left out of the DIFS ranking. **The forest itself still uses them.**

A forest does not need scaling, because a question like "is it above this value?" works on any scale. We keep it so both models see the same input.

## Step 2 · Train the forest

**Where:** `fit`, lines 56–58, and lines 174–182.

```python
def fit(x, y, weight, seed, trees):
    return RandomForestClassifier(n_estimators=trees, min_samples_leaf=2, max_samples=0.5,
                                  class_weight=weight, n_jobs=-1, random_state=seed).fit(x, y)
```

| Setting | Value | Meaning |
|---|---|---|
| `n_estimators` | 100 | Number of trees |
| `min_samples_leaf` | 2 | Every final answer must rest on at least 2 rows. This limits memorising |
| `max_samples` | 0.5 | For each tree, rows equal to half the training set are drawn at random, with replacement |
| `class_weight` | `balanced_subsample` | Rare classes count more, based on the rows each tree receives |
| `n_jobs` | −1 | Use all processor cores |
| `random_state` | 42 | Makes the run repeatable |

```python
options = {}
for w in [None, "balanced_subsample"]:
    m = fit(tx, ty, w, seed, a.trees)
    options[f1_score(vy, m.predict(vx), average="macro")] = (w, m)
weight, rf = options[max(options)]  # chosen on validation only
pred = rf.predict(x)
clean = dict(accuracy=100 * accuracy_score(y, pred), **pr(y, pred), macro_f1=100 * f1_score(y, pred, average="macro"))
```

- Two forests are trained, without and with class weights.
- The one with the better **validation** macro F1 is kept. Here it was the **weighted** forest.
- The test set is used only after this choice.

**How it answers:** each tree gives a probability for every class, the forest averages the 100 answers, and the highest wins. There are no epochs, learning rate or backpropagation.

**Result:** 97.45% accuracy, 97.53% macro F1. 3,218 errors in 126,248 rows. All but 2 are between De-authentication and DDoS.

![F1 for each class](../../figures/ap-class-f1.png)

## Step 3 · DIFS feature ranking

**Where:** `difs`, lines 99–131, and `fpc_scores`, lines 71–96.

DIFS gives each feature a score made of two equal halves:

```python
score = 0.5 * norm(mpi[cols]) + 0.5 * norm(fpc)
```

| Half | Question it answers | How |
|---|---|---|
| **MPI** (importance) | How much does this feature affect the prediction? | SHAP, or LIME |
| **FPC** (functionality) | Does the model get worse if we flatten this feature? | Replace it with its cluster centre and measure the drop in macro F1 |

**SHAP** (lines 107–110) shares the prediction between the features, as if they were players sharing a prize. **LIME** (lines 114–120) makes 1,024 small changes around one record and fits a simple model to see which features matter there.

```python
macro = lambda a: f1_score(y, rf.predict(a), average="macro", zero_division=0)
base, out = macro(x), []
for j in cols:
    changed = x.copy()
    changed[:, j] = centres[:, j]
    out.append(base - macro(changed))
return np.array(out)
```

This is the FPC loop: take the normal score, replace one column at a time with cluster centres, and record how much macro F1 falls.

**On this device:** Only **1 of 27** ranked features has a non-zero FPC (`radiotap.length`), and its FPC is negative. After scaling, every other feature gets the same 0.5 from the FPC half. That is why no score in the top ten is below 0.5.

A likely reason is that the forest has many overlapping features. If one is replaced, others give the same information.

**Why SHAP and not Integrated Gradients, like the CNN?** Integrated Gradients needs gradients. A forest has none.

![Top-ten features of both models](../../figures/ap-difs.png)

## Step 4 · Attack and retrain

**Where:** lines 200–226.

```python
adv_test = run.batched_attack(cnn, x, y, fam, con, device, label="test")
adv_train = run.batched_attack(cnn, tx, ty, fam, con, device, label="train")
hard = fit(np.concatenate([tx, adv_train]), np.tile(ty, 2), weight, seed, a.trees)
del adv_train
for state, model in [("Initial", rf), ("Retrained", hard)]:
    p = model.predict(x)
    right = p == y
    still = model.predict(adv_test) == y
```

1. Build attacked copies of the test and training rows. **A forest has no gradients, so FGSM and BIM are built on the CNN** and then given to the forest.
2. Train a new forest on clean **plus** attacked training rows, so twice the data (883,734 rows).
3. Score the original and the retrained forest on clean and attacked test rows.

There are 5 feature lists (all features, SHAP, LIME, and the CNN's IG and LIME lists) × 2 attacks = **10 retrained forests**.

## Step 5 · Direct attack on the forest

**Where:** `direct_robust`, lines 134–151.

```python
for _ in range(queries):
    if not len(alive):
        break
    sign = rng.choice([-1.0, 1.0], size=(len(alive), x.shape[1])).astype(np.float32)
    cand = np.clip(x[pick[alive]] + run.EPS * sign, lo[alive], hi[alive])
    alive = alive[rf.predict(cand) == y[pick[alive]]]
return 100 * len(alive) / len(pick)
```

- Takes 1,000 rows that the forest classifies correctly.
- Up to 100 times per row, it changes the features by +0.03 or −0.03 at random.
- A row counts as robust if none of the tries fools the forest.

This is a weak attack. A smarter attacker could do more damage.

## Results under attack

Share of correct rows that stay correct:

| Attacked features | Attack | Before: copied | Before: direct | After: copied | After: direct |
|---|---|---:|---:|---:|---:|
| All 50 features | FGSM | 89.47% | 58.1% | 100% | 71.4% |
| All 50 features | BIM | 89.75% | 58.1% | 100% | 70.9% |
| SHAP top 10 | FGSM | 99.97% | 100% | 100% | 97.1% |
| SHAP top 10 | BIM | 99.97% | 100% | 100% | 97.3% |
| LIME top 10 | FGSM | 99.97% | 100% | 100% | 96.3% |
| LIME top 10 | BIM | 99.97% | 100% | 100% | 96.8% |

*"Copied" = built on the CNN. "Direct" = random search on the forest. "After" = after adversarial retraining.*

> [!WARNING]
> The 100% after retraining is only against **copied attacks of the kind it was trained on**. The direct column shows that the forest can still be fooled.

## Step 6 · Compare

**Where:** `compare`, lines 229–259. It writes the forest and CNN scores side by side into CSV files, stored in [results](../results/).

## Questions about this code

**Why does it confuse De-authentication with DDoS?**
On this device the two classes look very similar, and some rows have identical features with different labels. The CNN has the same problem.

**Why does the forest win on Reconnaissance?**
It caught all four rows with no false alarm. With four test rows, this is not strong evidence.

**How is it different from the CNN?**

| | CNN | Random Forest |
|---|---|---|
| Learns by | Gradients, over epochs | Building trees once |
| Reads | Neighbouring columns together | One feature per question |
| Column order matters | Yes | No |
| Needs scaling | Yes | No |
| Importance method | Integrated Gradients, LIME | SHAP, LIME |

## What to remember

- Same data as the CNN, 100 trees, class weights, one seed (42).
- The attacks come from the CNN because a forest has no gradients.
- Identifier and clock columns are left out of the ranking but are still used by the model.
