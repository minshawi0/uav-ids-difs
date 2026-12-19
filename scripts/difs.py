"""Validation-only DIFS diagnostic. Never rank encoded or known identifier fields."""

import argparse
import json

import numpy as np
import pandas as pd
import torch
from captum.attr import IntegratedGradients
from lime.lime_tabular import LimeTabularExplainer
from preproc_lib import ID_COLUMNS, UNSAFE
from preprocess import OUT, digest, dump
from sklearn.cluster import KMeans
from sklearn.metrics import f1_score, silhouette_score
from threadpoolctl import threadpool_limits
from train_cnn import load, model, predict, tensors


def normalize(a):
    return (a - a.min()) / (np.ptp(a) or 1.0)


def rank(path, per_class):
    stats, classes = load(path)
    if stats["keep_ids"] or stats["categorical_columns"]:
        raise ValueError("DIFS requires default numeric features")
    run = json.loads((path / "metrics.json").read_text())
    if run["manifest"] != digest(path / "stats.json") or run["model"] != digest(path / "cnn.pt"):
        raise ValueError("checkpoint does not match dataset")
    seed = stats["seed"]
    torch.manual_seed(seed)
    names = json.loads((path / "feature_names.json").read_text())
    if set(names) & (ID_COLUMNS | UNSAFE):
        raise ValueError("excluded field present")
    net = model(len(names), len(classes))
    net.load_state_dict(torch.load(path / "cnn.pt", map_location="cpu", weights_only=True))
    net.eval()

    def sample(split, n):
        frame = pd.read_parquet(path / (split + ".parquet"))
        return tensors(
            pd.concat(
                [g.sample(min(len(g), n), random_state=seed) for _, g in frame.groupby("label")]
            )
        )

    tx, ty = sample("train", 512)
    x, y = sample("val", per_class)
    ig = IntegratedGradients(net).attribute(x, target=y, n_steps=16, internal_batch_size=len(x))
    mpi = ig.abs().mean(0).flatten().numpy()
    probs = predict(net, x).softmax(1)
    hard = int(probs[torch.arange(len(y)), y].argmin())
    explainer = LimeTabularExplainer(
        tx[:, 0].numpy(), feature_names=names, random_state=seed, discretize_continuous=False
    )
    target = int(y[hard])

    def probability(a):
        return predict(net, torch.as_tensor(a, dtype=torch.float32)[:, None]).softmax(1).numpy()

    local = explainer.explain_instance(
        x[hard, 0].numpy(), probability, labels=[target], num_samples=512, num_features=len(names)
    )
    centers = x.clone()
    clusters = {}
    for i, cls in enumerate(classes):
        if cls == "Normal":
            continue
        train = tx[ty == i, 0].numpy()
        best = -np.inf
        for k in range(2, min(6, len(train), len(np.unique(train, axis=0)) + 1)):
            km = KMeans(n_clusters=k, n_init=5, random_state=seed).fit(train)
            if len(np.unique(km.labels_)) < 2:
                continue
            score = silhouette_score(train, km.labels_)
            if score > best:
                best = score
                clusters[cls] = k
                centers[y == i, 0] = torch.from_numpy(
                    km.cluster_centers_[km.predict(x[y == i, 0].numpy())]
                )
    base = f1_score(y, probs.argmax(1), average="macro")
    fpc = []
    for j in range(len(names)):
        changed = x.clone()
        changed[:, :, j] = centers[:, :, j]
        fpc.append(base - f1_score(y, predict(net, changed).argmax(1), average="macro"))
    scores = 0.5 * normalize(mpi) + 0.5 * normalize(np.asarray(fpc))
    if not np.isfinite(scores).all():
        raise ValueError("invalid ranking")
    ranking = [
        {"feature": names[j], "mpi": float(mpi[j]), "fpc": float(fpc[j]), "score": float(scores[j])}
        for j in np.argsort(-scores)
    ]
    result = {
        "model": run["model"],
        "validation_rows": len(x),
        "clusters": clusters,
        "lime_class": classes[target],
        "lime": dict(local.as_list(label=target)),
        "top10": [v["feature"] for v in ranking[:10]],
        "ranking": ranking,
    }
    dump(path / "difs.json", result)
    print(path, result["top10"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--per-class", type=int, default=64)
    args = p.parse_args()
    with threadpool_limits(2):
        for name in args.paths:
            rank(OUT / name, args.per_class)
