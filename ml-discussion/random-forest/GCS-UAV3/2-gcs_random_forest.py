"""Part B: give Random Forest the same steps as the CNN, on Part A's frozen data (pay3.tgz).

Steps per scenario: clean train/test -> DIFS (SHAP+FPC, LIME+FPC) -> FGSM/BIM on all and DIFS
features -> adversarial retraining -> retest -> CNN vs RF comparison.

Differences forced by the model (state them in the write-up):
  * A forest has no gradients. FGSM/BIM examples are built on Part A's ORIGINAL CNN (transfer).
  * Integrated Gradients needs gradients, so SHAP (same all-zero baseline) takes its place.
  * "direct" is an extra random-search black-box attack on the forest itself. It is weak.
"""
import argparse, importlib.util, json, os, time
from pathlib import Path

os.environ.update(UAV_IDS_EPS="0.03", UAV_IDS_STEP="0.003", UAV_IDS_ITERS="10")  # paper settings

import numpy as np
import pandas as pd
import shap, torch
from lime.lime_tabular import LimeTabularExplainer
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, silhouette_score

A = "final-results/01-reproduction/"
EXCLUDED = {"UAV": A + "independent/uav/excluded.csv",
            "AP": A + "04-difs/01-access-point/phase-2/excluded.csv",
            "GCS": A + "04-difs/03-gcs/colab/excluded.csv"}
LABELS = {"UAV": A + "02-uav/round-2/label_classes.json",
          "AP": A + "01-access-point/round-2/label_classes.json",
          "GCS": A + "03-gcs/round-4/label_classes.json"}
RUNNER = A + "06-robustness/code/round-2/difs-robustness-runner.py"
CNN_TABLE = A + "06-robustness/round-2-eps-0.03/results/table-12-17.csv"
CNN_CLEAN = {"UAV": (96.28, 85.97), "AP": (95.99, 94.63), "GCS": (90.33, 67.36)}  # acc, macro F1


def pr(y, p):
    return dict(macro_precision=100 * precision_score(y, p, average="macro", zero_division=0),
                macro_recall=100 * recall_score(y, p, average="macro", zero_division=0))


def pr_from_confusion(file):
    """Macro precision and recall from a saved confusion matrix (rows = true, columns = predicted)."""
    m = pd.read_csv(file).to_numpy(float)
    d = np.diag(m)
    return dict(macro_precision=100 * np.mean(d / np.maximum(m.sum(0), 1)),
                macro_recall=100 * np.mean(d / np.maximum(m.sum(1), 1)))


def load_runner(repo):
    spec = importlib.util.spec_from_file_location("runner", repo / RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fit(x, y, weight, seed, trees):
    return RandomForestClassifier(n_estimators=trees, min_samples_leaf=2, max_samples=0.5,
                                  class_weight=weight, n_jobs=-1, random_state=seed).fit(x, y)


def capped(y, cap, seed):
    rng = np.random.default_rng(seed)
    return np.concatenate([rng.choice(np.flatnonzero(y == c), min(cap, int((y == c).sum())),
                                      replace=False) for c in np.unique(y)])


def norm(a):
    return (a - a.min()) / (np.ptp(a) or 1.0)


def fpc_scores(rf, tx, ty, x, y, cols, normal, seed):
    """Macro-F1 loss when one column is replaced by the row's own-class cluster centre."""
    centres = x.copy()
    for c in np.unique(y):
        if c == normal:
            continue
        train = tx[ty == c][:, cols]
        best = None
        for k in range(2, min(5, len(train) - 1, len(np.unique(train, axis=0))) + 1):
            km = KMeans(k, n_init=5, random_state=seed).fit(train)
            if len(np.unique(km.labels_)) < 2:
                continue
            q = silhouette_score(train, km.labels_)
            if best is None or q > best[0]:
                best = (q, km)
        if best:
            rows = np.flatnonzero(y == c)
            km = best[1]
            centres[np.ix_(rows, cols)] = km.cluster_centers_[km.predict(x[rows][:, cols])]
    macro = lambda a: f1_score(y, rf.predict(a), average="macro", zero_division=0)
    base, out = macro(x), []
    for j in cols:
        changed = x.copy()
        changed[:, j] = centres[:, j]
        out.append(base - macro(changed))
    return np.array(out)


def difs(rf, tx, ty, vx, vy, names, eligible, normal, seed, out):
    cols = [names.index(f) for f in eligible]
    ti, vi = capped(ty, 512, seed), capped(vy, 64, seed)
    tx, ty, x, y = tx[ti], ty[ti], vx[vi], vy[vi]
    fpc = fpc_scores(rf, tx, ty, x, y, cols, normal, seed)
    cls = {c: i for i, c in enumerate(rf.classes_)}

    print("  SHAP...", flush=True)
    sv = shap.TreeExplainer(rf, data=np.zeros((1, x.shape[1])), feature_perturbation="interventional",
                            model_output="raw").shap_values(x, check_additivity=False)
    sv = np.stack(sv, -1) if isinstance(sv, list) else sv  # rows, columns, classes
    shap_mpi = np.abs(np.stack([sv[i, :, cls[c]] for i, c in enumerate(y)])).mean(0)

    print("  LIME...", flush=True)
    rf.n_jobs = 1  # much faster for many small predictions
    explainer = LimeTabularExplainer(tx, feature_names=names, discretize_continuous=False, random_state=seed)
    lime = np.zeros(len(names))
    for row, c in zip(x, y):
        e = explainer.explain_instance(row, rf.predict_proba, labels=[cls[c]],
                                       num_samples=1024, num_features=len(names))
        for j, w in e.as_map()[cls[c]]:
            lime[j] += abs(w) / len(x)
    rf.n_jobs = -1

    tops = {}
    for method, mpi in [("SHAP + FPC", shap_mpi), ("LIME + FPC", lime)]:
        score = 0.5 * norm(mpi[cols]) + 0.5 * norm(fpc)
        table = pd.DataFrame(dict(feature=eligible, mpi=mpi[cols], fpc=fpc, score=score))
        table = table.sort_values(["score", "feature"], ascending=[False, True]).reset_index(drop=True)
        table.insert(0, "rank", range(1, len(table) + 1))
        table.to_csv(out / f"difs-{method.split()[0].lower()}.csv", index=False)
        tops[method] = table.feature[:10].tolist()
    return tops


def direct_robust(rf, run, x, y, con, seed, rows=1000, queries=100):
    """Random-sign search inside the same epsilon box, against the forest itself."""
    good = np.flatnonzero(rf.predict(x) == y)
    rng = np.random.default_rng(seed)
    pick = rng.choice(good, min(rows, len(good)), replace=False)
    xb, yb = torch.from_numpy(x[pick]), torch.from_numpy(y[pick])
    if con is None:
        lo, hi = xb - run.EPS, xb + run.EPS
    else:
        lo, hi, _ = con.bounds(xb, yb)
    lo, hi, alive = lo.numpy(), hi.numpy(), np.arange(len(pick))
    for _ in range(queries):
        if not len(alive):
            break
        sign = rng.choice([-1.0, 1.0], size=(len(alive), x.shape[1])).astype(np.float32)
        cand = np.clip(x[pick[alive]] + run.EPS * sign, lo[alive], hi[alive])
        alive = alive[rf.predict(cand) == y[pick[alive]]]
    return 100 * len(alive) / len(pick)


def scenario(s, seed, a, run):
    out = a.out / s / f"seed{seed}"
    out.mkdir(parents=True, exist_ok=True)
    if (out / "results.csv").exists():
        print("SKIP finished", s, seed)
        return
    t0 = time.time()
    pk, di = a.kit / "kaggle-packages" / s, a.kit / "difs-inputs" / s
    with np.load(pk / "training-cohorts.npz") as d:
        tx, ty, vx, vy = (d[k] for k in ["train_x", "train_y", "val_x", "val_y"])
    with np.load(pk / "test-cohort.npz") as d:
        x, y = d["x"], d["y"]
    tx, vx, x = (v.astype(np.float32) for v in (tx, vx, x))
    ty, vy, y = (v.astype(np.int64) for v in (ty, vy, y))
    names = json.loads((di / "feature_names.json").read_text())
    labels = json.loads((a.repo / LABELS[s]).read_text())
    normal = next(i for i, n in enumerate(labels) if n.lower() in ("normal", "benign"))
    banned = set(pd.read_csv(a.repo / EXCLUDED[s]).excluded_feature)
    eligible = [n for n in names if n not in banned]

    print(f"== {s} seed {seed}: clean training", flush=True)
    options = {}
    for w in [None, "balanced_subsample"]:
        m = fit(tx, ty, w, seed, a.trees)
        options[f1_score(vy, m.predict(vx), average="macro")] = (w, m)
    weight, rf = options[max(options)]  # chosen on validation only
    pred = rf.predict(x)
    clean = dict(accuracy=100 * accuracy_score(y, pred), **pr(y, pred), macro_f1=100 * f1_score(y, pred, average="macro"))
    pd.DataFrame(confusion_matrix(y, pred)).to_csv(out / "confusion.csv", index=False)

    print("  DIFS ranking", flush=True)
    tops = difs(rf, tx, ty, vx, vy, names, eligible, normal, seed, out)
    (out / "settings.json").write_text(json.dumps(dict(
        seed=seed, trees=a.trees, class_weight=weight, eps=run.EPS, step=run.STEP, iters=run.ITERS,
        top10=tops), indent=2))

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    factory = run.load_factory(pk)
    man = dict(width=x.shape[1], classes=int(ty.max()) + 1)
    cnn = run.load_net(factory, man, pk / "original-best.pt", device)
    mu = np.stack([tx[ty == k].mean(0) for k in range(man["classes"])])
    sd = np.stack([tx[ty == k].std(0) for k in range(man["classes"])])
    lists = {"all": None, **tops}
    for method, file in [("CNN IG + FPC", "top10.csv"), ("CNN LIME + FPC", "lime-top10.csv")]:
        lists[method] = pd.read_csv(di / file).sort_values("rank").feature[:10].tolist()

    results = []
    for method, top in lists.items():
        con = cpu_con = None
        if top:
            mask = np.zeros(man["width"], np.float32)
            mask[[names.index(f) for f in top]] = 1
            con = run.Constraint(mask, mu - sd, mu + sd, device)
            cpu_con = run.Constraint(mask, mu - sd, mu + sd, "cpu")
        for fam in ["FGSM", "BIM"]:
            print(f"  attack + retrain: {method} {fam}", flush=True)
            adv_test = run.batched_attack(cnn, x, y, fam, con, device, label="test")
            adv_train = run.batched_attack(cnn, tx, ty, fam, con, device, label="train")
            hard = fit(np.concatenate([tx, adv_train]), np.tile(ty, 2), weight, seed, a.trees)
            del adv_train
            for state, model in [("Initial", rf), ("Retrained", hard)]:
                p = model.predict(x)
                right = p == y
                still = model.predict(adv_test) == y
                results.append(dict(
                    scenario=s, seed=seed, method=method, family=fam, state=state,
                    clean_pct=100 * right.mean(), **pr(y, p), macro_f1=100 * f1_score(y, p, average="macro"),
                    transfer_robust_pct=100 * (right & still).sum() / right.sum(),
                    direct_robust_pct=direct_robust(model, run, x, y, cpu_con, seed)))
            del hard
    pd.DataFrame([dict(scenario=s, seed=seed, minutes=(time.time() - t0) / 60, **clean)]).to_csv(
        out / "clean.csv", index=False)
    pd.DataFrame(results).to_csv(out / "results.csv", index=False)


def compare(a):
    rf = pd.concat(map(pd.read_csv, a.out.glob("*/seed*/results.csv")))
    cl = pd.concat(map(pd.read_csv, a.out.glob("*/seed*/clean.csv")))
    # precision and recall come from the saved confusion matrices, so finished runs need no retraining
    extra = pd.DataFrame([pr_from_confusion(a.out / r.scenario / f"seed{r.seed}" / "confusion.csv")
                          for r in cl.itertuples()], index=cl.index)
    cl[extra.columns] = extra
    cols = ["accuracy", "macro_precision", "macro_recall", "macro_f1"]
    cl[["scenario", "seed"] + cols].round(2).to_csv(a.out / "clean-per-seed.csv", index=False)
    cl = cl.groupby("scenario")[cols + ["minutes"]].mean()
    cnn_clean = pd.read_csv(a.out.parent / "cnn-clean.csv").set_index("scenario")
    for s in cl.index:
        for c in cols:
            cl.loc[s, "cnn_" + c] = cnn_clean.loc[s, c]
    cl.round(2).to_csv(a.out / "comparison-clean.csv")

    keys = ["scenario", "method", "family", "state"]
    rf = rf.groupby(keys, as_index=False)[["clean_pct", "transfer_robust_pct", "direct_robust_pct"]].mean()
    cnn = pd.read_csv(a.repo / CNN_TABLE)
    # CNN Initial = white-box on itself. CNN Retrained = transfer (same test inputs as RF).
    cnn["cnn_robust_pct"] = np.where(cnn.state == "Initial", cnn.whitebox_robust_pct, cnn.transfer_robust_pct)
    cnn = cnn[keys + ["clean_pct", "cnn_robust_pct", "whitebox_robust_pct"]].rename(
        columns={"clean_pct": "cnn_clean_pct", "whitebox_robust_pct": "cnn_whitebox_pct"})
    # CNN's own lists give identical attack inputs; RF's SHAP list is the counterpart of CNN's IG list.
    left = rf.assign(cnn_method=rf.method.replace(
        {"SHAP + FPC": "IG + FPC", "CNN IG + FPC": "IG + FPC", "CNN LIME + FPC": "LIME + FPC"}))
    both = left.merge(cnn.rename(columns={"method": "cnn_method"}),
                      on=["scenario", "cnn_method", "family", "state"], how="left")
    both.drop(columns="cnn_method").round(2).to_csv(a.out / "comparison-robustness.csv", index=False)
    print(cl.round(2).to_string())
    print(both.drop(columns="cnn_method").round(2).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--kit", type=Path, required=True, help="unpacked pay3.tgz folder")
    p.add_argument("--out", type=Path, default=Path("rf-results"))
    p.add_argument("--scenarios", nargs="+", default=["GCS", "AP", "UAV"])
    p.add_argument("--seeds", nargs="+", type=int, default=[42])
    p.add_argument("--trees", type=int, default=100)
    a = p.parse_args()
    run = load_runner(a.repo)
    for s in a.scenarios:
        for seed in a.seeds:
            scenario(s, seed, a, run)
    compare(a)
