# 6 · Habiba: DIFS: feature selection for both models

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** After **Mariam**, then **Farah** · **Report sections:** 4.3.2, 4.3.3

## What to say

Use your own words. This is a guide, not a text to read out.

**What DIFS is (80 seconds)**

> DIFS means Dual-Impact Feature Selection. Every feature gets two scores. The first is importance: how much the model depends on it. The second is called FPC: we replace the feature with a typical value and see how much the model gets worse. We add half of each and keep the best ten.

**The methods (30 seconds)**

> For the CNN we measured importance with Integrated Gradients and LIME. A forest has no gradients, so there we used SHAP and LIME.

**Results for both models (70 seconds)**

> On the drone, four features are in all four lists, for example the frame length and the data rate. On the access point there are three. On the ground station there are none, so the two models rely on different features. For the forest, the second score is almost always zero, so its ranking comes mostly from SHAP or LIME.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. CNN: importance with Integrated Gradients

```python
ig=IntegratedGradients(net)
attr,delta=ig.attribute(x,baselines=0.,target=y,n_steps=256,internal_batch_size=len(x),return_convergence_delta=True)
assert torch.isfinite(attr).all()
scores=pd.Series(attr.abs().mean(0).flatten().numpy(),index=names).loc[eligible].sort_values(ascending=False)
ranking=scores.rename_axis('feature').reset_index(name='mean_absolute_IG')
ranking['normalized_MPI']=(scores.values-scores.min())/(scores.max()-scores.min() or 1)
```

> Start from an all-zero record and move to the real one in 256 steps. The result shows how much each feature changes the answer. Then we scale the scores between 0 and 1.

[Full file](../../../final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb)

### 2. CNN: the second score, FPC

```python
rows=[]
for feature in eligible:
    frame=subset.copy()
    frame[feature]=refs[feature]
    score=macro(frame)
    rows.append(dict(feature=feature,baseline_macro_f1=baseline,comparison_macro_f1=score,FPC=baseline-score))
```

> Replace one feature with the centre of its cluster and measure macro F1 again. The drop is the FPC.

[Full file](../../../final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb)

### 3. CNN: join the two scores

```python
rank["normalized_FPC"]=(rank.FPC-rank.FPC.min())/span
rank["combined_score"]=.5*rank.normalized_MPI+.5*rank.normalized_FPC
```

> Scale the FPC between 0 and 1. The final score is half importance and half FPC.

[Full file](../../../final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb)

### 4. Forest: importance with SHAP

```python
sv = shap.TreeExplainer(rf, data=np.zeros((1, x.shape[1])), feature_perturbation="interventional",
                        model_output="raw").shap_values(x, check_additivity=False)
sv = np.stack(sv, -1) if isinstance(sv, list) else sv  # rows, columns, classes
shap_mpi = np.abs(np.stack([sv[i, :, cls[c]] for i, c in enumerate(y)])).mean(0)
```

> A forest has no gradients, so we use SHAP. It shares the prediction between the features. We take the average size of each share.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 107–110

### 5. Forest: importance with LIME

```python
explainer = LimeTabularExplainer(tx, feature_names=names, discretize_continuous=False, random_state=seed)
lime = np.zeros(len(names))
for row, c in zip(x, y):
    e = explainer.explain_instance(row, rf.predict_proba, labels=[cls[c]],
                                   num_samples=1024, num_features=len(names))
    for j, w in e.as_map()[cls[c]]:
        lime[j] += abs(w) / len(x)
```

> For each record, LIME makes 1,024 small changes and fits a simple model. The weights show which features matter there.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 114–120

### 6. Forest: FPC

```python
macro = lambda a: f1_score(y, rf.predict(a), average="macro", zero_division=0)
base, out = macro(x), []
for j in cols:
    changed = x.copy()
    changed[:, j] = centres[:, j]
    out.append(base - macro(changed))
return np.array(out)
```

> The same idea as the CNN: change one column at a time and measure how much macro F1 falls.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 90–96

### 7. Forest: final score and top 10

```python
for method, mpi in [("SHAP + FPC", shap_mpi), ("LIME + FPC", lime)]:
    score = 0.5 * norm(mpi[cols]) + 0.5 * norm(fpc)
    table = pd.DataFrame(dict(feature=eligible, mpi=mpi[cols], fpc=fpc, score=score))
    table = table.sort_values(["score", "feature"], ascending=[False, True]).reset_index(drop=True)
    table.insert(0, "rank", range(1, len(table) + 1))
    table.to_csv(out / f"difs-{method.split()[0].lower()}.csv", index=False)
    tops[method] = table.feature[:10].tolist()
```

> Half importance and half FPC. Sort from high to low and keep the first ten.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 124–130

## Numbers to know by heart

| What | Value |
|---|---:|
| Features kept | 10 |
| Score | 0.5 × MPI + 0.5 × FPC |
| CNN, IG and LIME agree: UAV / AP / GCS | 8 / 9 / 3 of 10 |
| Forest, SHAP and LIME agree: UAV / AP / GCS | 8 / 8 / 7 of 10 |
| In all four lists: UAV / AP / GCS | 4 / 3 / 0 |
| Forest features with non-zero FPC: UAV / AP / GCS | 0 of 25 / 1 of 27 / 12 of 76 |

## Show this

![UAV rankings](../../figures/uav-difs.png)

The charts for [AP](../../figures/ap-difs.png) and [GCS](../../figures/gcs-difs.png) are on the DIFS page.

## Questions you may get

<details>
<summary><b>Does IG mean Information Gain?</b></summary>

No. It means Integrated Gradients. It measures how the CNN’s answer changes while the input moves from zero to its real value.
</details>

<details>
<summary><b>Did you train the models on ten features?</b></summary>

No. The models use all features. The ten are used to explain the models and to limit the attacks.
</details>

<details>
<summary><b>Why is FPC zero for the forest?</b></summary>

Probably because its features overlap. When we change one, another gives the same information.
</details>

<details>
<summary><b>Why do you use K-means?</b></summary>

It finds the typical values of each attack. We replace a feature with the centre of its cluster.
</details>

<details>
<summary><b>Why call GCS features field_14 and so on?</b></summary>

The headers in that file look shifted, so we use the column position and don’t claim a meaning.
</details>

> [!WARNING]
> **Don't say:** that the ten features are enough to detect attacks. We did not test that.

## Hand over

> "Now we know the important features. Farah will show what happens when an attacker changes them."

## More detail, if you want it

1. [DIFS explained](../../difs/README.md): your main page, with the results of both models
2. “Which features matter most” in the forest pages: [UAV](../../random-forest/UAV-UAV1/1-round-and-why.md), [AP](../../random-forest/AP-UAV2/1-round-and-why.md), [GCS](../../random-forest/GCS-UAV3/1-round-and-why.md)
