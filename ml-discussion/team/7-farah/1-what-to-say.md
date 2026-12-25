# 7 · Farah: Attacks, retraining and the final comparison

[Overview](../../OVERVIEW.md) · **Your code:** [2-code.py](2-code.py) · **Time:** 3 minutes · **Turn:** After **Habiba**, you **close** the discussion · **Report sections:** 4.3.4, 4.3.5, 4.3.6

## What to say

Use your own words. This is a guide, not a text to read out.

**The attacks (50 seconds)**

> A real attacker can change traffic slightly to avoid detection. We tested this with two attacks. FGSM makes one step and BIM makes ten small steps. The total change is tiny, 0.03. We attacked all features, and then only the ten DIFS features.

**Results (70 seconds)**

> When all features were attacked on the drone, the CNN kept about 95% of its correct answers and the forest only about 61%. On the access point it was 94% and 90%. When only ten features were attacked, both models stayed above 96%. Then we retrained with the attacked rows. Against the same attacks both reached about 100%. Against new direct attacks they were much weaker, down to 37% for the forest on the ground station.

**Conclusion (60 seconds)**

> Random Forest is better on clean data for all three devices. The CNN is stronger on the drone and access point when all features are attacked. The forest also misses De-authentication on the ground station. So neither model is ready for real use yet. Next we would use more seeds, remove the time and identifier columns, and test stronger attacks.

## The code you explain

Show the block and say the sentence under it. You don’t need to read the code line by line.

### 1. The attack: FGSM and BIM

```python
def attack(net, x, y, family, con):
    """x: (B, W) standardized, y: (B,). Returns adversarial (B, W). con=None -> unconstrained full input."""
    loss_fn = torch.nn.CrossEntropyLoss()
    if con is None:
        lower, upper, mask = x - EPS, x + EPS, torch.ones_like(x)
    else:
        lower, upper, _ = con.bounds(x, y); mask = con.mask.expand_as(x)
    steps, size = (1, EPS) if family == "FGSM" else (ITERS, STEP)
    adv = x.clone()
    for _ in range(steps):
        adv.requires_grad_(True)
        loss = loss_fn(net(adv[:, None, :]), y)
        grad, = torch.autograd.grad(loss, adv)
        with torch.no_grad():
            adv = adv + size * torch.sign(grad) * mask
            adv = torch.minimum(torch.maximum(adv, lower), upper)
        adv = adv.detach()
    if not torch.isfinite(adv).all(): raise ArithmeticError("Nonfinite adversarial batch")
```

> `steps, size` is the difference between them: FGSM makes 1 step of 0.03 and BIM makes 10 steps of 0.003. The gradient gives the direction. The last lines keep the total change inside the limit.

[Full file](../../../final-results/01-reproduction/06-robustness/code/round-2/difs-robustness-runner.py), lines 73–90

### 2. Attack only the ten DIFS features

```python
def bounds(self, x, y):
    lower = torch.maximum(self.lo[y], x - EPS); upper = torch.minimum(self.hi[y], x + EPS)
    empty = lower > upper
    lower = torch.where(empty, x, lower); upper = torch.where(empty, x, upper)
    keep = self.mask.bool().expand_as(x)
    return torch.where(keep, lower, x), torch.where(keep, upper, x), (empty & keep)
```

> Each value must stay within 0.03 of the original and inside the normal range of its class. Features outside the top ten don’t change.

[Full file](../../../final-results/01-reproduction/06-robustness/code/round-2/difs-robustness-runner.py), lines 66–71

### 3. Attack the forest with the CNN’s rows

```python
adv_test = run.batched_attack(cnn, x, y, fam, con, device, label="test")
adv_train = run.batched_attack(cnn, tx, ty, fam, con, device, label="train")
hard = fit(np.concatenate([tx, adv_train]), np.tile(ty, 2), weight, seed, a.trees)
del adv_train
```

> A forest has no gradients, so the attack is built on the CNN. Then we train a new forest on the clean rows plus the attacked rows.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 210–213

### 4. Measure what stays correct

```python
for state, model in [("Initial", rf), ("Retrained", hard)]:
    p = model.predict(x)
    right = p == y
    still = model.predict(adv_test) == y
    results.append(dict(
        scenario=s, seed=seed, method=method, family=fam, state=state,
        clean_pct=100 * right.mean(), **pr(y, p), macro_f1=100 * f1_score(y, p, average="macro"),
        transfer_robust_pct=100 * (right & still).sum() / right.sum(),
        direct_robust_pct=direct_robust(model, run, x, y, cpu_con, seed)))
```

> We test the forest before and after retraining. The score is the share of correct rows that stay correct after the attack.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 214–222

### 5. Direct attack on the forest

```python
for _ in range(queries):
    if not len(alive):
        break
    sign = rng.choice([-1.0, 1.0], size=(len(alive), x.shape[1])).astype(np.float32)
    cand = np.clip(x[pick[alive]] + run.EPS * sign, lo[alive], hi[alive])
    alive = alive[rf.predict(cand) == y[pick[alive]]]
return 100 * len(alive) / len(pick)
```

> Up to 100 times, add or subtract 0.03 at random. A row survives only if no try fools the forest.

[Full file](../../random-forest/UAV-UAV1/2-uav_random_forest.py), lines 145–151

## Numbers to know by heart

| What | Value |
|---|---:|
| Attack size (ε) | 0.03 |
| UAV, all features, FGSM: CNN / forest | 94.75% / 60.76% |
| AP, all features, FGSM: CNN / forest | 94.54% / 89.47% |
| After retraining, same attacks | 99.76–100% |
| GCS forest, direct attack: before / after | 93.6% / about 37% |
| Clean accuracy, forest: UAV / AP / GCS | 100.00% / 97.45% / 96.82% |
| Clean accuracy, CNN: UAV / AP / GCS | 96.28% / 95.99% / 90.33% |

## Show this

![Attacks on all features](../../figures/attacks-all-features.png)

![Clean scores](../../figures/clean-scores.png)

## Questions you may get

<details>
<summary><b>Which model is better?</b></summary>

The forest on clean data. The CNN on UAV and AP when all features are attacked. On GCS under attack we can’t tell.
</details>

<details>
<summary><b>Why does the forest get the CNN’s attacks?</b></summary>

FGSM and BIM need gradients and a forest has none. So we build the attack on the CNN and give the same rows to the forest.
</details>

<details>
<summary><b>Why can’t you compare them on GCS?</b></summary>

The CNN faced a direct attack and the forest a copied one, which is easier. So a higher number for the forest does not prove it is stronger.
</details>

<details>
<summary><b>Is the model robust after retraining?</b></summary>

Only against the attacks it was trained on. New direct attacks still work.
</details>

<details>
<summary><b>Would these attacks work on a real network?</b></summary>

We don’t know. We changed numbers in a table and did not send real packets.
</details>

> [!WARNING]
> **Don't say:** "retraining made the models 100% robust", or that the forest is stronger under attack on GCS.

## Hand over

> "That was our work. Thank you, we are ready for your questions."

## More detail, if you want it

1. [Attacks, retraining and the final comparison](../../attacks/README.md): your main page
2. [Random Forest overview](../../random-forest/README.md): the fair conclusion
