"""Check all six saved AP models from the source CSV. No training or pickle loading."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import classification_report, confusion_matrix

HERE = Path(__file__).resolve().parent
RESOURCES = HERE.parent / "resources"
sys.path[:0] = [str(RESOURCES / name) for name in ("scripts", "part1")]
from baseline import model, predict
from preproc_lib import Preprocessor, parse_all
from preprocess import SCENARIOS, canonical_label, digest, hashes, partition, read_csv


def read(path):
    return json.loads(path.read_text())


def evaluate(folder, features, classes, x, y):
    checks = read(folder / "checks.json")
    settings = read(folder / "settings.json")
    if settings["features"] != features or settings["classes"] != classes:
        raise ValueError("Label or input order mismatch")
    if digest(folder / "best.pt") != checks["checkpoint"]:
        raise ValueError("Checkpoint hash mismatch")
    net = model(len(features), len(classes))
    net.load_state_dict(torch.load(folder / "best.pt", map_location="cpu", weights_only=True))
    predicted = predict(net, x, "cpu").argmax(1).numpy()
    matrix = confusion_matrix(y, predicted)
    saved = pd.read_csv(folder / "confusion.csv", index_col=0)
    np.testing.assert_array_equal(matrix, saved.loc[classes, classes].values)
    report = classification_report(y, predicted, target_names=classes, output_dict=True)
    recorded = read(folder / "test.json")
    for group in classes + ["macro avg", "weighted avg"]:
        for metric, value in recorded[group].items():
            np.testing.assert_allclose(report[group][metric], value, rtol=0, atol=1e-10)
    np.testing.assert_allclose(report["accuracy"], recorded["accuracy"], rtol=0, atol=1e-10)
    print(folder.relative_to(HERE), "PASS", matrix.trace(), "correct out of", len(y), flush=True)


def verify(csv):
    torch.set_num_threads(4)
    stats = read(HERE / "round-2/stats.json")
    if digest(csv) != stats["input_sha256"]:
        raise ValueError("Source AP CSV differs from the recorded experiment")
    raw = read_csv(csv)
    y = raw.pop("Normal").dropna().map(canonical_label)
    parsed, _, cats = parse_all(raw.loc[y.index], keep_ids=True)
    del raw
    y = y[~hashes(parsed.assign(label=y)).duplicated()]
    parsed = parsed.loc[y.index]
    classes = sorted(y.unique())
    r1, r2, r3 = [HERE / f"round-{i}" for i in (1, 2, 3)]
    previous = partition(y, False, 42)
    current = []
    for name in ("train", "val", "test"):
        f = name + "_rows.npy"
        if digest(r2 / f) != stats["sha256"][f] or digest(r3 / f) != digest(r2 / f):
            raise ValueError(f"Partition mismatch for {name}")
        current.append(np.load(r2 / f, allow_pickle=False))
    np.testing.assert_array_equal(np.sort(np.concatenate(current)), y.index)
    for (train, _, test), folders in [
        (previous, [r1, r1 / "repeat"]),
        (current, [r2, r3 / "seed-43", r3 / "seed-44", r3 / "seed-45"]),
    ]:
        fitted = Preprocessor.fit(parsed.loc[train], cats)
        arr = fitted.standardize(parsed.loc[test]).to_numpy(copy=True)
        x = torch.from_numpy(arr)[:, None, :]
        labels = y.loc[test].map(dict(zip(classes, range(len(classes))))).to_numpy()
        for folder in folders:
            evaluate(folder, list(parsed), classes, x, labels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=SCENARIOS["ap"]["path"])
    verify(parser.parse_args().csv)
