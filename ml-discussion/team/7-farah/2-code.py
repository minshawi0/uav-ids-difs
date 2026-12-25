"""Farah: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. The attack: FGSM and BIM
# From: final-results/01-reproduction/06-robustness/code/round-2/difs-robustness-runner.py, lines 73-90
# ======================================================================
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


# ======================================================================
# 2. Attack only the ten DIFS features
# From: final-results/01-reproduction/06-robustness/code/round-2/difs-robustness-runner.py, lines 66-71
# ======================================================================
def bounds(self, x, y):
    lower = torch.maximum(self.lo[y], x - EPS); upper = torch.minimum(self.hi[y], x + EPS)
    empty = lower > upper
    lower = torch.where(empty, x, lower); upper = torch.where(empty, x, upper)
    keep = self.mask.bool().expand_as(x)
    return torch.where(keep, lower, x), torch.where(keep, upper, x), (empty & keep)


# ======================================================================
# 3. Attack the forest with the CNN’s rows
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 210-213
# ======================================================================
adv_test = run.batched_attack(cnn, x, y, fam, con, device, label="test")
adv_train = run.batched_attack(cnn, tx, ty, fam, con, device, label="train")
hard = fit(np.concatenate([tx, adv_train]), np.tile(ty, 2), weight, seed, a.trees)
del adv_train


# ======================================================================
# 4. Measure what stays correct
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 214-222
# ======================================================================
for state, model in [("Initial", rf), ("Retrained", hard)]:
    p = model.predict(x)
    right = p == y
    still = model.predict(adv_test) == y
    results.append(dict(
        scenario=s, seed=seed, method=method, family=fam, state=state,
        clean_pct=100 * right.mean(), **pr(y, p), macro_f1=100 * f1_score(y, p, average="macro"),
        transfer_robust_pct=100 * (right & still).sum() / right.sum(),
        direct_robust_pct=direct_robust(model, run, x, y, cpu_con, seed)))


# ======================================================================
# 5. Direct attack on the forest
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 145-151
# ======================================================================
for _ in range(queries):
    if not len(alive):
        break
    sign = rng.choice([-1.0, 1.0], size=(len(alive), x.shape[1])).astype(np.float32)
    cand = np.clip(x[pick[alive]] + run.EPS * sign, lo[alive], hi[alive])
    alive = alive[rf.predict(cand) == y[pick[alive]]]
return 100 * len(alive) / len(pick)
