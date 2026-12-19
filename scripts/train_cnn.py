"""CNN baseline. Only consume audited UAV/AP outputs."""

import argparse
import copy
import json
import time

import numpy as np
import pandas as pd
import torch
from preprocess import OUT, digest, dump, hashes
from sklearn.metrics import classification_report
from torch import nn


def model(width, classes):
    layers = []
    channels = 1
    for filters in (64, 128, 256):
        layers += [
            nn.Conv1d(channels, filters, 3, padding=1),
            nn.ReLU(),
            nn.BatchNorm1d(filters),
            nn.MaxPool1d(2),
        ]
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
        nn.Linear(256, classes),
    )


def load(path):
    stats = json.loads((path / "stats.json").read_text())
    if stats.get("schema") != 2 or stats["key"] not in ("uav", "ap") or stats["overlap"]["same_xy"]:
        raise ValueError("unverified or quarantined inputs")
    for f, sha in stats["sha256"].items():
        if digest(path / f) != sha:
            raise ValueError(f"changed file {f}")
    classes = json.loads((path / "label_classes.json").read_text())
    return stats, classes


def tensors(table):
    return (
        torch.from_numpy(table.iloc[:, :-1].to_numpy(copy=True)).unsqueeze(1),
        torch.from_numpy(table.label.to_numpy(copy=True)).long(),
    )


@torch.no_grad()
def predict(net, x, device="cpu"):
    return torch.cat([net(b.to(device)).cpu() for b in x.split(512)])


def train(path, epochs, limit):
    stats, classes = load(path)
    seed = stats["seed"]
    torch.manual_seed(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    frames = [pd.read_parquet(path / (s + ".parquet")) for s in ("train", "val", "test")]
    train_df, val, test = frames
    if limit:
        train_df = train_df.groupby("label", group_keys=False).apply(
            lambda g: g.sample(min(len(g), limit), random_state=seed)
        )
    x, y = tensors(train_df)
    vx, vy = tensors(val)
    net = model(x.size(-1), len(classes)).to(device)
    weights = torch.bincount(y, minlength=len(classes)).float().reciprocal()
    loss = nn.CrossEntropyLoss(weight=weights.to(device))
    opt = torch.optim.Adam(net.parameters(), lr=0.001)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
    best, history = float("inf"), []
    for epoch in range(epochs):
        start = time.time()
        net.train()
        for idx in torch.randperm(len(x)).split(512):
            opt.zero_grad()
            loss(net(x[idx].to(device)), y[idx].to(device)).backward()
            opt.step()
        net.eval()
        value = nn.functional.cross_entropy(predict(net, vx, device), vy, weight=weights).item()
        if not np.isfinite(value):
            raise ArithmeticError("nonfinite validation loss")
        history.append(value)
        print(path, epoch + 1, value, round(time.time() - start, 1), "seconds", flush=True)
        scheduler.step(value)
        if value < best:
            best, best_epoch, state = value, epoch, copy.deepcopy(net.state_dict())
        if epoch - best_epoch >= 10:
            break
    net.load_state_dict(state)
    torch.save(net.cpu().state_dict(), path / "cnn.pt")
    tx, ty = tensors(test)
    pred = predict(net, tx).argmax(1).numpy()
    combined = pd.concat(frames, ignore_index=True)
    h = hashes(combined.drop(columns="label"))
    clean = combined.label.groupby(h).transform("nunique").to_numpy()[-len(test) :] == 1

    def metrics(mask):
        return classification_report(
            ty.numpy()[mask],
            pred[mask],
            labels=np.arange(len(classes)),
            target_names=classes,
            output_dict=True,
            zero_division=0,
        )

    result = {
        "scenario": stats["key"],
        "split": stats["split"],
        "seed": seed,
        "torch": str(torch.__version__),
        "train_rows": len(y),
        "limit_per_class": limit,
        "validation_loss": history,
        "best_epoch": best_epoch + 1,
        "manifest": digest(path / "stats.json"),
        "model": digest(path / "cnn.pt"),
        "all_test": metrics(np.ones(len(test), bool)),
        "unambiguous_test": metrics(clean),
    }
    dump(path / "metrics.json", result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--epochs", type=int, default=25)
    p.add_argument("--limit", type=int, default=0, help="smoke test cap per training class")
    args = p.parse_args()
    torch.set_num_threads(4)
    for name in args.paths:
        train(OUT / name, args.epochs, args.limit)
