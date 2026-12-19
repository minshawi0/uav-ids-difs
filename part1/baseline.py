"""Part 1 clean baseline. Run with the verified ZIP or an existing processed directory."""

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch import nn

ARCHIVE_SHA = "4d1e01a603c3ad8ae2a8e33ec8eb5fb0271bc789d46baa1554075a71c0eb11c6"
PAPER = {"ap": (126248, 0.960, 0.970), "uav": (169482, 0.960, 0.860)}
PRESETS = {"table8": (20, 2048, 5), "check": (1, 2048, 5), "previous": (1, 512, 10)}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def extract(archive, root):
    if sha(archive) != ARCHIVE_SHA:
        raise ValueError("Select the unchanged UAV-NIDD-verified.zip from the first run.")
    with zipfile.ZipFile(archive) as z:
        for item in z.namelist():
            if item.startswith(("processed/ap/", "processed/uav/")):
                z.extract(item, root)
    return root / "processed"


def model(width, n):
    layers = []
    channels = 1
    for filters in (64, 128, 256):
        layers.extend(
            [
                nn.Conv1d(channels, filters, 3, padding=1),
                nn.ReLU(),
                nn.BatchNorm1d(filters),
                nn.MaxPool1d(2),
            ]
        )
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
        nn.Linear(256, n),
    )


def verify(path, key, keep):
    s = read(path / "stats.json")
    if (s["key"], s["schema"], s["split"], s["keep_ids"], s["overlap"]["same_xy"]) != (
        key,
        2,
        "random",
        keep,
        0,
    ):
        raise ValueError("Unexpected scenario, split or overlap")
    for file, expected in s["sha256"].items():
        if sha(path / file) != expected:
            raise ValueError(f"Changed input {path / file}")
    names = read(path / "feature_names.json")
    classes = read(path / "label_classes.json")
    keys = set()
    data = []
    for split in ("train", "val", "test"):
        frame = pd.read_parquet(path / (split + ".parquet"))
        if (
            list(frame) != names + ["label"]
            or len(frame) != s["rows_saved"][split]
            or not np.isfinite(frame.values).all()
        ):
            raise ValueError(split)
        h = set(pd.util.hash_pandas_object(frame, index=False).tolist())
        if keys.intersection(h):
            raise ValueError("Identical feature-label pair crosses splits")
        keys.update(h)
        x = torch.from_numpy(frame[names].to_numpy(dtype=np.float32, copy=True))[:, None, :]
        y = torch.from_numpy(frame.label.to_numpy(copy=True)).long()
        if torch.bincount(y).tolist() != [s["support"][split][c] for c in classes]:
            raise ValueError("Incorrect class counts")
        data.append((x, y))
    return s, names, classes, data


@torch.no_grad()
def predict(net, x, device):
    net.eval()
    return torch.cat([net(b.to(device)).cpu() for b in x.split(512)])


def run(root, out, key="ap", profile="keep-ids", preset="table8"):
    if key not in PAPER or profile not in ("keep-ids", "audited"):
        raise ValueError("Only AP and UAV are enabled")
    path = root / key
    if profile == "keep-ids":
        path = path / profile
    s, names, classes, data = verify(path, key, profile == "keep-ids")
    (x, y), (vx, vy), (tx, ty) = data
    epochs, batch, patience = PRESETS[preset]
    torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.manual_seed(s["seed"])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    out.mkdir(exist_ok=False, parents=True)
    config = {
        "scenario": key,
        "profile": profile,
        "preset": preset,
        "epochs": epochs,
        "batch": batch,
        "patience": patience,
        "seed": s["seed"],
        "device": device,
        "torch": str(torch.__version__),
        "sklearn": sklearn.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "manifest": sha(path / "stats.json"),
        "features": names,
        "classes": classes,
        "rows": s["rows_saved"],
        "learning_rate": 0.001,
        "dropout": 0.3,
        "scheduler_patience": 3,
    }
    save(out / "settings.json", config)
    print(key, profile, preset, device, len(names), "features", s["rows_saved"], flush=True)
    net = model(len(names), len(classes)).to(device)
    weights = torch.bincount(y).float().reciprocal()
    loss = nn.CrossEntropyLoss(weight=weights.to(device))
    opt = torch.optim.Adam(net.parameters(), lr=0.001)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
    best = float("inf")
    history = []
    for epoch in range(1, epochs + 1):
        net.train()
        for idx in torch.randperm(len(x)).split(batch):
            opt.zero_grad()
            loss(net(x[idx].to(device)), y[idx].to(device)).backward()
            opt.step()
        logits = predict(net, vx, device)
        value = nn.functional.cross_entropy(logits, vy, weight=weights).item()
        if not np.isfinite(value):
            raise ArithmeticError("Invalid validation loss")
        history.append(
            {
                "epoch": epoch,
                "val_loss": value,
                "val_accuracy": float((logits.argmax(1) == vy).float().mean()),
            }
        )
        pd.DataFrame(history).to_csv(out / "learning.csv", index=False)
        print(f"Epoch {epoch}/{epochs}  validation loss {value:.5f}", flush=True)
        scheduler.step(value)
        if value < best:
            best, best_epoch = value, epoch
            torch.save(net.state_dict(), out / "best.pt")
        if epoch - best_epoch >= patience:
            break
    net.load_state_dict(torch.load(out / "best.pt", map_location=device, weights_only=True))
    pred = predict(net, tx, device).argmax(1).numpy()
    report = classification_report(
        ty.numpy(), pred, target_names=classes, output_dict=True, zero_division=0
    )
    save(out / "test.json", report)
    pd.DataFrame([report[c] for c in classes], index=classes).to_csv(
        out / "classes.csv", index_label="class"
    )
    pd.DataFrame(confusion_matrix(ty.numpy(), pred), index=classes, columns=classes).to_csv(
        out / "confusion.csv", index_label="actual"
    )
    rows = [["Paper (different support)", *PAPER[key]]]
    if (path / "metrics.json").exists():
        prior = read(path / "metrics.json")
        if (
            prior["manifest"] == config["manifest"]
            and len(prior["validation_loss"]) == 1
            and prior["model"] == sha(path / "cnn.pt")
        ):
            old = prior["all_test"]
            rows.append(
                [
                    "Previous one epoch",
                    int(old["macro avg"]["support"]),
                    old["accuracy"],
                    old["macro avg"]["f1-score"],
                ]
            )
    rows.append(
        [
            f"{preset} (best epoch {best_epoch})",
            len(ty),
            report["accuracy"],
            report["macro avg"]["f1-score"],
        ]
    )
    table = pd.DataFrame(rows, columns=["source", "test_rows", "accuracy", "macro_f1"])
    table.to_csv(out / "comparison.csv", index=False)
    save(
        out / "checks.json",
        {
            "verified_inputs": True,
            "identical_xy_across_splits": 0,
            "completed_epochs": len(history),
            "best_epoch": best_epoch,
            "checkpoint": sha(out / "best.pt"),
            "paper_support_matches": len(ty) == PAPER[key][0],
            "exact_reproduction_claimed": False,
        },
    )
    print(table.to_string(index=False), flush=True)
    return table


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("processed"))
    p.add_argument("--scenario", choices=PAPER, default="ap")
    p.add_argument("--profile", choices=["keep-ids", "audited"], default="keep-ids")
    p.add_argument("--preset", choices=PRESETS, default="table8")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        data = extract(a.data, Path(tmp)) if a.data.suffix == ".zip" else a.data
        run(data, a.out, a.scenario, a.profile, a.preset)
        shutil.make_archive(str(a.out), "zip", a.out)
