"""Build independently fitted random and contiguous per-class splits."""

import argparse
import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow
import sklearn
from preproc_lib import CLOCKS, Preprocessor, parse_all

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "extracted"
OUT = ROOT / "processed"
REPORTS = ROOT / "reports"
SEED = 42

SCENARIOS = {
    "uav": {
        "title": "Scenario 1 - UAV",
        "path": RAW / "uav" / "UAV-Case1-Label.csv",
        "label": "Label",
    },
    "ap": {
        "title": "Scenario 2 - Access Point",
        "path": RAW / "ap" / "Access Point Case2 Label.csv",
        "label": "Normal",
    },
    "gcs": {
        "title": "Scenario 3 - GCS",
        "path": RAW / "gcs" / "GCS-Case 3" / "GSC Case3 Label .csv",
        "label": "label",
    },
}

# One spelling per attack class (the three CSVs disagree with each other and with themselves).
LABEL_MAP = {
    "bruteforce": "Brute-Force",
    "brute-force": "Brute-Force",
    "ddos": "DDoS",
    "dos": "DoS",
    "de-authentication": "De-authentication",
    "fakelanding": "Fake Landing",
    "fake landing": "Fake Landing",
    "icmp flooding": "ICMP Flooding",
    "udp flooding": "UDP Flooding",
    "jamming": "GPS Jamming",
    "mitm": "MITM",
    "normal": "Normal",
    "reconnassiance": "Reconnaissance",
    "reconnaissance": "Reconnaissance",
    "reco": "Reconnaissance",
    "scanning": "Scanning",
    "replay": "Replay",
    "reply": "Replay",
    "evil": "Evil Twin",
    "ewil twin": "Evil Twin",
    "evil twin": "Evil Twin",
}

# Paper Table 6 (class -> rows) for the comparison in the report. None = not in that scenario.
PAPER_TABLE6 = {
    "uav": {
        "DDoS": 193171,
        "DoS": 3213,
        "UDP Flooding": 152775,
        "ICMP Flooding": 47544,
        "De-authentication": 14606,
        "Brute-Force": 175925,
        "Scanning": 9030,
        "Reconnaissance": 6,
        "GPS Jamming": 41600,
        "Fake Landing": 24050,
        "MITM": 151586,
        "Replay": 25977,
        "Normal": 7923,
    },
    "ap": {
        "DDoS": 31591,
        "DoS": 23612,
        "De-authentication": 155488,
        "Brute-Force": 172509,
        "Evil Twin": 10034,
        "Scanning": 70319,
        "Reconnaissance": 20,
        "Fake Landing": 24584,
        "MITM": 5016,
        "Replay": 8525,
        "Normal": 129541,
    },
    "gcs": {
        "DDoS": 93862,
        "DoS": 206681,
        "De-authentication": 1321,
        "Brute-Force": 10161,
        "Evil Twin": 59,
        "Scanning": 44464,
        "Reconnaissance": 14285,
        "Fake Landing": 489,
        "MITM": 2472,
        "Normal": 97,
    },
}


def read_csv(path):
    try:
        return pd.read_csv(path, low_memory=False, encoding="utf-8")
    except UnicodeDecodeError:  # the UAV file contains raw bytes
        return pd.read_csv(path, low_memory=False, encoding="latin-1")


def canonical_label(v):
    k = str(v).strip().lower()
    if k not in LABEL_MAP:
        raise ValueError(f"unknown label {v!r} - add it to LABEL_MAP")
    return LABEL_MAP[k]


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def hashes(x):
    return pd.util.hash_pandas_object(x, index=False)


def partition(y, blocks, seed):
    rng = np.random.default_rng(seed)
    groups = [[], [], []]
    for _, g in y.groupby(y):
        ids = g.index.to_numpy()
        if len(ids) < 3:
            raise ValueError("need at least three unique rows per class")
        if not blocks:
            ids = rng.permutation(ids)
        n = max(1, round(0.15 * len(ids)))
        for part, a in zip(groups, (ids[: -2 * n], ids[-2 * n : -n], ids[-n:])):
            part.extend(a)
    return [np.sort(a) for a in groups]


def overlap(train, test):
    x = hashes(train.drop(columns="label"))
    t = hashes(test.drop(columns="label"))
    same = hashes(test).isin(hashes(train))
    bounds = train.label.groupby(x).agg(["min", "max"])
    diff = t.isin(bounds.index) & (
        (t.map(bounds["min"]) != test.label) | (t.map(bounds["max"]) != test.label)
    )
    best = test.groupby([t, "label"]).size().groupby(level=0).max().sum()
    return {
        "same_xy": int(same.sum()),
        "different_label": int(diff.sum()),
        "different_label_share": float(diff.mean()),
        "test_ceiling": float(best / len(t)),
    }


def counts(y):
    return y.value_counts().to_dict()


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def build(key, keep_ids=False, seed=SEED):
    if key == "gcs":
        raise ValueError("GCS quarantined pending source and label confirmation")
    spec = SCENARIOS[key]
    raw = read_csv(spec["path"])
    label = raw.pop(spec["label"]).dropna()
    y = label.map(canonical_label)
    spellings = {k: [canonical_label(k), n] for k, n in counts(label).items()}
    print(key, spellings, flush=True)
    data = raw.loc[y.index]
    variants = {"labelled": counts(y), "paper": PAPER_TABLE6[key]}
    for name, cols in [("all", set()), ("without_clocks", CLOCKS)]:
        frame = data.drop(columns=list(cols), errors="ignore")
        variants[name] = counts(y[~frame.assign(label=y).duplicated()])
        del frame
    parsed, log, cats = parse_all(data, keep_ids)
    del data
    keep = ~hashes(parsed.assign(label=y)).duplicated()
    y = y[keep]
    parsed = parsed.loc[y.index]
    variants["parsed"] = counts(y)
    conflict = hashes(parsed).duplicated(keep=False)
    classes = sorted(y.unique())
    labels = y.map(dict(zip(classes, range(len(classes)))))
    base = OUT / key
    if keep_ids:
        base /= "keep-ids"
    if seed != SEED:
        base /= f"seed-{seed}"
    meta = {
        "schema": 2,
        "key": key,
        "seed": seed,
        "keep_ids": keep_ids,
        "rows_raw": len(raw),
        "labelled": len(label),
        "parsed_unique": len(y),
        "spellings": spellings,
        "variants": variants,
        "columns": log,
        "categorical_columns": cats,
        "conflicting_rows": int(conflict.sum()),
        "input_sha256": digest(spec["path"]),
        "versions": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "sklearn": sklearn.__version__,
            "joblib": joblib.__version__,
            "pyarrow": pyarrow.__version__,
        },
    }
    for block in [False, True] if seed == SEED else [False]:
        out = base / "blocks" if block else base
        out.mkdir(parents=True, exist_ok=True)
        ids = partition(y, block, seed)
        obj = Preprocessor.fit(parsed.loc[ids[0]], cats)
        frames, support, files, seen = {}, {}, [], set()
        for name, idx in zip(["train", "val", "test"], ids):
            z = obj.standardize(parsed.loc[idx])
            z["label"] = labels.loc[idx]
            # Imputation, unknown categories and float32 can collapse distinct vectors.
            h = hashes(z)
            z = z.loc[~h.isin(seen)]
            seen.update(h.tolist())
            support[name] = counts(y.loc[z.index])
            frames[name] = z
            files.extend([name + ".parquet", name + "_rows.npy"])
            z.to_parquet(out / files[-2], index=False)
            np.save(out / files[-1], z.index.to_numpy())
        files += ["preprocessor.joblib", "label_classes.json", "feature_names.json"]
        joblib.dump(obj.state, out / files[-3])
        dump(out / files[-2], classes)
        dump(out / files[-1], list(parsed))
        metrics = overlap(frames["train"], frames["test"])
        extremes = (
            pd.DataFrame([f.drop(columns="label").abs().max() for f in frames.values()])
            .max()
            .to_dict()
        )
        stats = dict(
            meta,
            split="blocks" if block else "random",
            support=support,
            rows_saved={n: len(f) for n, f in frames.items()},
            max_abs_z=extremes,
            overlap=metrics,
            sha256={f: digest(out / f) for f in files},
        )
        dump(out / "stats.json", stats)
        print(out, stats["rows_saved"], metrics, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("keys", nargs="*")
    p.add_argument("--keep-ids", action="store_true")
    p.add_argument("--seed", type=int, default=SEED)
    args = p.parse_args()
    for k in args.keys or ["uav", "ap"]:
        build(k, args.keep_ids, args.seed)
