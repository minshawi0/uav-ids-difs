"""Offline DIFS-constrained robustness evaluation (Tables 15-17), independent protocol.

Perturbations act only on the ten DIFS features of one ranking method (IG + FPC or LIME + FPC).
Each perturbed value stays inside the L-inf ball of radius epsilon around the clean value AND inside
the true class's training band mean +/- one standard deviation for that feature (reading of Eqs. 10-11,
using per-class training statistics instead of cluster centres). Where the clean value lies outside the
band so that the two intervals do not overlap, that feature is left unchanged for that row.
Gradients are true-label, unweighted cross-entropy on standardized model inputs, as in the full-input
runner (ART 1.20.1). FGSM: one signed step of size epsilon. BIM: 10 signed steps of size 0.01 with
projection after every step, no random start.

Hardening reuses the full-input recipe: static equal clean/augmented training rows crafted against the
initial model, inverse-frequency weighted loss, Adam 0.001, ReduceLROnPlateau(patience 3), batch 2048,
at most 20 epochs, patience 5, selection by minimum weighted clean validation loss. The test cohort is
never loaded during training.

Retrained models are scored two ways: white-box (attack recomputed against the retrained model, the
primary score, matching the full-input runner) and transfer (test examples crafted against the initial
model, then classified by the retrained model; supplementary, closer to a literal reading of Sec. 4.5).
No raw traffic or modified inputs are saved. No functionality-preservation claim.
"""
import argparse, hashlib, importlib.util, json, time
from pathlib import Path
import numpy as np
import pandas as pd
import torch

import os as _os
EPS = float(_os.environ.get("UAV_IDS_EPS", "0.1")); STEP = float(_os.environ.get("UAV_IDS_STEP", "0.01")); ITERS = int(_os.environ.get("UAV_IDS_ITERS", "10")); SEED = int(_os.environ.get("UAV_IDS_SEED", "42")); MAXEP = int(_os.environ.get("UAV_IDS_MAX_EPOCHS", "20"))

def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def atomic_json(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp"); tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n"); tmp.replace(path)

def atomic_save(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp"); torch.save(obj, tmp); tmp.replace(path)

def fixed_json(path, value):
    if path.exists():
        if json.loads(path.read_text()) != value: raise ValueError(f"Configuration changed: {path}")
    else:
        atomic_json(path, value)

def load_factory(bundle):
    spec = importlib.util.spec_from_file_location("trusted_model_defs", bundle / "model_defs.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod.model

def load_net(factory, m, file, device):
    net = factory(m["width"], m["classes"]).to(device)
    net.load_state_dict(torch.load(file, map_location=device, weights_only=True)); return net.eval()

def check_arrays(x, y, n, m):
    if x.shape != (n, m["width"]) or y.shape != (n,): raise ValueError("Unexpected cohort shape")
    if not np.isfinite(x).all() or y.min() < 0 or y.max() >= m["classes"]: raise ValueError("Invalid cohort values")
    return x.astype(np.float32), y.astype(np.int64)

class Constraint:
    """Feature mask plus per-class band [mu - sd, mu + sd] from the training cohort."""
    def __init__(self, mask, lo, hi, device):
        self.mask = torch.as_tensor(mask, dtype=torch.float32, device=device)
        self.lo = torch.as_tensor(lo, dtype=torch.float32, device=device)
        self.hi = torch.as_tensor(hi, dtype=torch.float32, device=device)
    def bounds(self, x, y):
        lower = torch.maximum(self.lo[y], x - EPS); upper = torch.minimum(self.hi[y], x + EPS)
        empty = lower > upper
        lower = torch.where(empty, x, lower); upper = torch.where(empty, x, upper)
        keep = self.mask.bool().expand_as(x)
        return torch.where(keep, lower, x), torch.where(keep, upper, x), (empty & keep)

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
    return adv

def batched_attack(net, x, y, family, con, device, batch=4096, label=""):
    out = np.empty_like(x)
    for s in range(0, len(y), batch):
        e = min(s + batch, len(y))
        xb = torch.from_numpy(x[s:e]).to(device); yb = torch.from_numpy(y[s:e]).to(device)
        out[s:e] = attack(net, xb, yb, family, con).cpu().numpy()
        if e == len(y) or e % 65536 < batch: print(f"{label}: {e}/{len(y)}", flush=True)
    return out

@torch.no_grad()
def predict(net, x, device, batch=4096):
    net.eval()
    return np.concatenate([net(torch.from_numpy(x[s:s + batch]).to(device)[:, None, :]).argmax(1).cpu().numpy()
                           for s in range(0, len(x), batch)])

def art_check(net, m, x, y, device):
    """Unconstrained full-input attacks here must match ART 1.20.1 (the full-input runner's tool)."""
    import art
    from art.attacks.evasion import FastGradientMethod, BasicIterativeMethod
    from art.estimators.classification import PyTorchClassifier
    c = PyTorchClassifier(model=net, loss=torch.nn.CrossEntropyLoss(), input_shape=(1, m["width"]),
                          nb_classes=m["classes"], device_type="gpu" if device.type == "cuda" else "cpu")
    onehot = np.eye(m["classes"], dtype=np.float32)[y]
    out = {}
    for fam, atk in [("FGSM", FastGradientMethod(estimator=c, norm=np.inf, eps=EPS, targeted=False, batch_size=128)),
                     ("BIM", BasicIterativeMethod(estimator=c, eps=EPS, eps_step=STEP, max_iter=ITERS, targeted=False,
                                                  batch_size=128, verbose=False))]:
        ref = atk.generate(x=x[:, None, :], y=onehot)[:, 0, :]
        mine = attack(net, torch.from_numpy(x).to(device), torch.from_numpy(y).to(device), fam, None).cpu().numpy()
        agree = float((predict(net, ref, device) == predict(net, mine, device)).mean())
        out[fam] = dict(max_abs_diff=float(np.abs(ref - mine).max()), prediction_agreement=agree)
        if agree < 0.995: raise ValueError(f"Own {fam} disagrees with ART: {out[fam]}")
    print("ART equivalence check:", out, flush=True)
    return out

def train(bundle, out, m, factory, family, con, device, common):
    out.mkdir(parents=True, exist_ok=True)
    cfg = dict(common, phase="defensive-training", family=family, seed=SEED, label_policy="true",
               augmentation="static equal clean/DIFS-augmented training rows crafted against the initial model",
               train_batch=2048, eval_batch=4096, max_epochs=MAXEP, patience=5, learning_rate=0.001,
               selection="minimum weighted clean validation loss", test_used_in_training=False)
    fixed_json(out / "settings.json", cfg)
    done = out / "train-complete.json"; best_path = out / "best.pt"
    if done.exists():
        s = json.loads(done.read_text())
        if digest(best_path) != s["best_sha256"]: raise ValueError("Completed checkpoint hash mismatch")
        print("SKIP verified training", out, flush=True); return best_path
    torch.manual_seed(SEED); np.random.seed(SEED)
    with np.load(bundle / "training-cohorts.npz", allow_pickle=False) as d:
        x, y = check_arrays(d["train_x"], d["train_y"], m["train_rows"], m)
        vx, vy = check_arrays(d["val_x"], d["val_y"], m["val_rows"], m)
    initial = load_net(factory, m, bundle / "original-best.pt", device)
    aug = batched_attack(initial, x, y, family, con, device, label=f"{family} training augmentation")
    del initial
    aug_sha = hashlib.sha256(np.ascontiguousarray(aug).tobytes()).hexdigest()
    tx = torch.from_numpy(np.concatenate([x, aug]))[:, None, :]; ty = torch.from_numpy(np.tile(y, 2))
    del aug, x, y
    vx = torch.from_numpy(vx)[:, None, :]; vy = torch.from_numpy(vy).to(device)
    net = load_net(factory, m, bundle / "original-best.pt", device)
    weights = torch.bincount(ty, minlength=m["classes"]).float().reciprocal().to(device)
    crit = torch.nn.CrossEntropyLoss(weight=weights)
    opt = torch.optim.Adam(net.parameters(), lr=0.001)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
    history = []; best = float("inf"); best_epoch = 0; best_model = None
    for epoch in range(1, MAXEP + 1):
        tick = time.monotonic(); net.train()
        for idx in torch.randperm(len(ty)).split(2048):
            opt.zero_grad(set_to_none=True)
            loss = crit(net(tx[idx].to(device)), ty[idx].to(device))
            if not torch.isfinite(loss): raise ArithmeticError("Nonfinite training loss")
            loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            logits = torch.cat([net(b.to(device)) for b in vx.split(4096)])
            value = float(crit(logits, vy)); acc = float((logits.argmax(1) == vy).float().mean())
        sched.step(value)
        history.append(dict(epoch=epoch, validation_loss=value, validation_accuracy=acc,
                            learning_rate=opt.param_groups[0]["lr"], seconds=time.monotonic() - tick))
        if value < best:
            best = value; best_epoch = epoch
            best_model = {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}
            atomic_save(best_path, best_model)
        pd.DataFrame(history).to_csv(out / "history.csv", index=False)
        print(f"{family} epoch {epoch}/{MAXEP} | val loss {value:.6f} | acc {acc:.4%} | best {best_epoch}", flush=True)
        if epoch - best_epoch >= 5: break
    atomic_json(done, dict(best_epoch=best_epoch, best_validation_loss=best, epochs=len(history),
                           augmentation_sha256=aug_sha, best_sha256=digest(best_path), completed=True))
    return best_path

def evaluate(out, m, factory, test_path, model_path, family, state, con, method, device, common, initial_path):
    out.mkdir(parents=True, exist_ok=True)
    cfg = dict(common, phase="held-out-evaluation", family=family, state=state, method=method,
               model_sha256=digest(model_path), test_sha256=digest(test_path), label_policy="true")
    fixed_json(out / "settings.json", cfg)
    sp = out / "summary.json"; cp = out / "paired.csv"
    if sp.exists():
        s = json.loads(sp.read_text())
        if digest(cp) != s["paired_sha256"]: raise ValueError("Paired CSV hash mismatch")
        print("SKIP verified evaluation", out, flush=True); return s
    tick = time.monotonic()
    with np.load(test_path, allow_pickle=False) as d:
        x, y = check_arrays(d["x"], d["y"], m["test_rows"], m); ids = d["sample_id"]
    if len(np.unique(ids)) != len(ids): raise ValueError("Duplicate test IDs")
    net = load_net(factory, m, model_path, device)
    clean = predict(net, x, device) == y
    if state == "Initial" and int(clean.sum()) != m["initial_clean_correct"]:
        raise ValueError("Frozen-model baseline count mismatch")
    adv = batched_attack(net, x, y, family, con, device, label=f"{method} {family} {state}")
    evaluated = predict(net, adv, device) == y
    delta = np.abs(adv - x)
    yt = torch.from_numpy(y).to(device)
    _, _, empty = con.bounds(torch.from_numpy(x).to(device), yt)
    blocked = float(empty.float().sum(1).mean().item())
    del adv
    c = int(clean.sum()); lost = int((clean & ~evaluated).sum())
    frame = dict(sample_id=ids, clean_correct=clean.astype(int), evaluated_correct=evaluated.astype(int))
    s = dict(scenario=m["scenario"], family=family, method=method, state=state, paired_n=len(y), clean_correct=c,
             new_errors=lost, clean_pct=100 * c / len(y), conditional_robust_pct=100 * (c - lost) / c,
             asr_pct=100 * lost / c, unconditional_pct=100 * float(evaluated.mean()),
             mean_abs_change_on_selected=float(delta[:, con.mask.cpu().numpy().astype(bool)].mean()),
             max_abs_change=float(delta.max()), mean_blocked_selected_features_per_row=blocked)
    if state == "Retrained":
        initial = load_net(factory, m, initial_path, device)
        tadv = batched_attack(initial, x, y, family, con, device, label=f"{method} {family} transfer")
        transferred = predict(net, tadv, device) == y
        tl = int((clean & ~transferred).sum())
        frame["transfer_correct"] = transferred.astype(int)
        s.update(transfer_new_errors=tl, transfer_conditional_robust_pct=100 * (c - tl) / c,
                 transfer_asr_pct=100 * tl / c, transfer_unconditional_pct=100 * float(transferred.mean()))
    pd.DataFrame(frame).to_csv(cp, index=False)
    s.update(seconds=time.monotonic() - tick, paired_sha256=digest(cp))
    atomic_json(sp, s); print(json.dumps(s, indent=2), flush=True); return s

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle", type=Path, required=True); p.add_argument("--test", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True); p.add_argument("--out", type=Path, required=True)
    p.add_argument("--features", type=Path, required=True, help="feature_names.json in model input order")
    p.add_argument("--ig", type=Path, required=True); p.add_argument("--lime", type=Path, required=True)
    p.add_argument("--families", nargs="+", default=["FGSM", "BIM"], choices=["FGSM", "BIM"])
    p.add_argument("--methods", nargs="+", default=["IG + FPC", "LIME + FPC"], choices=["IG + FPC", "LIME + FPC"])
    a = p.parse_args(); m = json.loads(a.manifest.read_text())
    for path, key in [(a.bundle / "training-cohorts.npz", "training_sha256"), (a.bundle / "original-best.pt", "model_sha256"), (a.test, "test_sha256")]:
        if digest(path) != m[key]: raise ValueError(f"SHA mismatch: {path}")
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    import os; torch.set_num_threads(os.cpu_count() or 4)
    names = json.loads(a.features.read_text())
    if len(names) != m["width"]: raise ValueError("Feature list width differs from manifest")
    lists = {"IG + FPC": a.ig, "LIME + FPC": a.lime}
    factory = load_factory(a.bundle)
    with np.load(a.bundle / "training-cohorts.npz", allow_pickle=False) as d:
        x, y = check_arrays(d["train_x"], d["train_y"], m["train_rows"], m)
    mu = np.stack([x[y == k].mean(0) for k in range(m["classes"])]); sd = np.stack([x[y == k].std(0) for k in range(m["classes"])])
    del x, y
    a.out.mkdir(parents=True, exist_ok=True)
    common = dict(scenario=m["scenario"], protocol="independent offline DIFS-constrained standardized tensor-space",
                  epsilon=EPS, bim_step=STEP, bim_iterations=ITERS, band="true-class training mean +/- 1 std",
                  torch=str(torch.__version__), device=torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu", manifest=m,
                  model_defs_sha256=digest(a.bundle / "model_defs.py"))
    with np.load(a.test, allow_pickle=False) as d:
        cx, cy = check_arrays(d["x"][:2048], d["y"][:2048], 2048, m) if m["test_rows"] >= 2048 else (None, None)
    check = art_check(load_net(factory, m, a.bundle / "original-best.pt", device), m, cx, cy, device)
    atomic_json(a.out / "art-equivalence.json", check)
    scores = []
    for method in a.methods:
        top = pd.read_csv(lists[method]).sort_values("rank")["feature"].tolist()[:10]
        missing = [f for f in top if f not in names]
        if len(top) != 10 or len(set(top)) != 10 or missing: raise ValueError(f"Bad DIFS list for {method}: {missing}")
        mask = np.zeros(m["width"], dtype=np.float32); mask[[names.index(f) for f in top]] = 1
        con = Constraint(mask, mu - sd, mu + sd, device)
        mcommon = dict(common, method=method, features=top, feature_list_sha256=digest(lists[method]))
        slug = "ig-fpc" if method.startswith("IG") else "lime-fpc"
        for family in a.families:
            base = a.out / slug / family.lower()
            scores.append(evaluate(base / "initial", m, factory, a.test, a.bundle / "original-best.pt", family, "Initial",
                                   con, method, device, mcommon, a.bundle / "original-best.pt"))
            ck = train(a.bundle, base / "training", m, factory, family, con, device, mcommon)
            scores.append(evaluate(base / "retrained", m, factory, a.test, ck, family, "Retrained", con, method,
                                   device, mcommon, a.bundle / "original-best.pt"))
            pd.DataFrame(scores).to_csv(a.out / "summary.csv", index=False)
    print("DIFS QUEUE COMPLETE:", a.out, flush=True)

if __name__ == "__main__":
    main()
