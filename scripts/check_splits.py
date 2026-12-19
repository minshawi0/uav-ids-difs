"""Verify on-disk data and replay the entire training transform from raw rows."""

import json
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from preproc_lib import ID_COLUMNS, UNSAFE, Preprocessor
from preprocess import (
    OUT,
    SCENARIOS,
    canonical_label,
    digest,
    hashes,
    overlap,
    read_csv,
)


def check(path, raw):
    stats = json.loads((path / "stats.json").read_text())
    for name, sha in stats["sha256"].items():
        if digest(path / name) != sha:
            raise ValueError(f"changed file {path / name}")
    obj = Preprocessor.load(path / "preprocessor.joblib")
    names = json.loads((path / "feature_names.json").read_text())
    labels = json.loads((path / "label_classes.json").read_text())
    if not stats["keep_ids"] and (obj.state["encoders"] or set(names) & (ID_COLUMNS | UNSAFE)):
        raise AssertionError("unexpected identifier or encoded field")
    tables, rows = {}, {}
    error = 0.0
    for split in ("train", "val", "test"):
        df = pd.read_parquet(path / f"{split}.parquet")
        ids = np.load(path / f"{split}_rows.npy")
        if list(df) != names + ["label"] or len(ids) != len(df) or not np.isfinite(df.values).all():
            raise AssertionError(split)
        actual = raw.loc[ids, SCENARIOS[stats["key"]]["label"]].map(canonical_label)
        np.testing.assert_array_equal(actual, np.array(labels)[df.label])
        if actual.value_counts().to_dict() != stats["support"][split] or set(actual) != set(labels):
            raise AssertionError("support mismatch")
        if split == "train":
            for i in range(0, len(ids), 50000):
                x = obj.transform(raw.loc[ids[i : i + 50000]]).values
                error = max(error, float(np.abs(x - df.iloc[i : i + 50000, :-1].values).max()))
            if error >= 1e-5:
                raise AssertionError(error)
        tables[split], rows[split] = df, actual
    for a, b in combinations(tables, 2):
        if hashes(tables[a]).isin(hashes(tables[b])).any() or len(
            rows[a].index.intersection(rows[b].index)
        ):
            raise AssertionError(f"overlap {a}/{b}")
        if stats["split"] == "blocks":
            for label in labels:
                if rows[a][rows[a] == label].index.max() >= rows[b][rows[b] == label].index.min():
                    raise AssertionError("out of order")
    metrics = overlap(tables["train"], tables["test"])
    if metrics != stats["overlap"]:
        raise AssertionError(metrics)
    print(path, "PASS", "train max error", error, metrics, flush=True)


if __name__ == "__main__":
    for key in sys.argv[1:] or ["uav", "ap"]:
        path = OUT / key
        spec = SCENARIOS[key.split("/")[0]]
        raw = read_csv(spec["path"])
        if digest(spec["path"]) != json.loads((path / "stats.json").read_text())["input_sha256"]:
            raise ValueError("raw file changed")
        check(path, raw)
        if (path / "blocks").is_dir():
            check(path / "blocks", raw)
