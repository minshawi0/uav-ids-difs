"""Audit source widths, raw spellings and nonnumeric tokens without fitting."""

import csv
import sys
from collections import Counter

from preproc_lib import ID_COLUMNS, UNSAFE, to_numeric
from preprocess import SCENARIOS, canonical_label, read_csv


def audit(key):
    spec = SCENARIOS[key]
    data = read_csv(spec["path"]).dropna(subset=[spec["label"]])
    print(key, len(data), "labelled rows")
    labels = data.pop(spec["label"])
    for value, n in labels.value_counts().items():
        print(repr(value), n, "->", canonical_label(value))
    with open(spec["path"], encoding="latin1", newline="") as f:
        reader = csv.reader(f)
        width = len(next(reader))
        values = set(labels)
        sizes = Counter(len(row) for row in reader if row and row[-1] in values)
        print("header width", width, "labelled widths", dict(sizes))
        if sizes != {width: len(data)}:
            raise ValueError("unexpected labelled row widths or counts")
    if key == "gcs":
        scan = data[labels.map(canonical_label) == "Scanning"].drop_duplicates()
        reco = data[labels.map(canonical_label) == "Reconnaissance"].drop_duplicates()
        print(
            "GCS quarantined",
            len(data.columns),
            "features",
            len(scan),
            "Scanning",
            len(reco),
            "Reconnaissance",
            len(scan.merge(reco)),
            "shared",
        )
        return
    rows = []
    for col in data:
        s = data[col].dropna()
        bad = s[to_numeric(s).isna()].astype(str)
        if len(bad):
            rows.append(
                (100 * (1 - len(bad) / len(s)), col, len(bad), bad.value_counts().head(4).to_dict())
            )
    for share, col, n, examples in sorted(rows):
        action = "drop" if col in ID_COLUMNS | UNSAFE or share < 90 else "impute"
        print(f"{col:32} {share:8.3f}% {n:8} {action:6} {str(examples)[:160]}")


if __name__ == "__main__":
    for key in sys.argv[1:] or ["uav", "ap"]:
        audit(key)
