#!/usr/bin/env python3
"""
Preprocessing for UAV-NIDD, following Alsaraireh et al., Drones 2026, 10, 503 (Section 4.2.1).

Paper steps:
  1. Data cleaning      - median imputation (numeric), mode imputation (categorical)
  2. Categorical coding - label encoding
  3. Feature scaling    - StandardScaler
  then a stratified 70 / 15 / 15 train / validation / test split.

Deviations from a literal reading (each one is explained in README.md):
  * rows with an empty label (a corrupted tail in the UAV file) and exact duplicate rows are dropped first
    (the paper's Table 6 counts only match after removing duplicates)
  * label names are unified (the CSVs spell the same class several ways)
  * the CSV cells are messy, so a text column is treated as numeric when >= 90 % of its
    values parse as numbers (hex like 0x0000 included); otherwise it is label-encoded
  * imputer / encoder / scaler are fitted on the TRAIN split only, then applied to val and test
  * +/- infinity is turned into NaN before imputation

Usage:  python scripts/preprocess.py            (all three scenarios)
        python scripts/preprocess.py uav ap     (some of them)
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "extracted"
OUT = ROOT / "processed"
REPORTS = ROOT / "reports"
SEED = 42
NUMERIC_PARSE_THRESHOLD = 0.90

SCENARIOS = {
    "uav": dict(title="Scenario 1 - UAV", path=RAW / "uav" / "UAV-Case1-Label.csv", label="Label"),
    "ap": dict(title="Scenario 2 - Access Point", path=RAW / "ap" / "Access Point Case2 Label.csv", label="Normal"),
    "gcs": dict(title="Scenario 3 - GCS", path=RAW / "gcs" / "GCS-Case 3" / "GSC Case3 Label .csv", label="label"),
}

# One spelling per attack class (the three CSVs disagree with each other and with themselves).
LABEL_MAP = {
    "bruteforce": "Brute-Force", "brute-force": "Brute-Force",
    "ddos": "DDoS", "dos": "DoS",
    "de-authentication": "De-authentication",
    "fakelanding": "Fake Landing", "fake landing": "Fake Landing",
    "icmp flooding": "ICMP Flooding", "udp flooding": "UDP Flooding",
    "jamming": "GPS Jamming",
    "mitm": "MITM", "normal": "Normal",
    "reconnassiance": "Reconnaissance", "reconnaissance": "Reconnaissance", "reco": "Reconnaissance",
    "scanning": "Scanning",
    "replay": "Replay", "reply": "Replay",
    "evil": "Evil Twin", "ewil twin": "Evil Twin", "evil twin": "Evil Twin",
}

# Paper Table 6 (class -> rows) for the comparison in the report. None = not in that scenario.
PAPER_TABLE6 = {
    "uav": {"DDoS": 193171, "DoS": 3213, "UDP Flooding": 152775, "ICMP Flooding": 47544, "De-authentication": 14606,
            "Brute-Force": 175925, "Scanning": 9030, "Reconnaissance": 6, "GPS Jamming": 41600,
            "Fake Landing": 24050, "MITM": 151586, "Replay": 25977, "Normal": 7923},
    "ap": {"DDoS": 31591, "DoS": 23612, "De-authentication": 155488, "Brute-Force": 172509, "Evil Twin": 10034,
           "Scanning": 70319, "Reconnaissance": 20, "Fake Landing": 24584, "MITM": 5016, "Replay": 8525,
           "Normal": 129541},
    "gcs": {"DDoS": 93862, "DoS": 206681, "De-authentication": 1321, "Brute-Force": 10161, "Evil Twin": 59,
            "Scanning": 44464, "Reconnaissance": 14285, "Fake Landing": 489, "MITM": 2472, "Normal": 97},
}


def read_csv(path):
    try:
        return pd.read_csv(path, low_memory=False, encoding="utf-8")
    except UnicodeDecodeError:  # the UAV file contains raw bytes
        return pd.read_csv(path, low_memory=False, encoding="latin-1")


def to_numeric(s):
    """Text -> float. Plain numbers and 0x.. hex are parsed, everything else becomes NaN."""
    n = pd.to_numeric(s, errors="coerce")
    miss = n.isna() & s.notna()
    if miss.any():
        txt = s[miss].astype(str)
        hexy = txt[txt.str.fullmatch(r"0[xX][0-9a-fA-F]+")]
        if len(hexy):
            lut = {v: float(int(v, 16)) for v in hexy.unique()}
            n.loc[hexy.index] = hexy.map(lut)
    return n.astype("float64")


def canonical_label(v):
    k = str(v).strip().lower()
    if k not in LABEL_MAP:
        raise ValueError(f"unknown label {v!r} - add it to LABEL_MAP")
    return LABEL_MAP[k]


def column_types(train):
    """Decide per column: 'numeric' or 'categorical' (and note what was found)."""
    types, notes = {}, {}
    for c in train.columns:
        s = train[c]
        if pd.api.types.is_numeric_dtype(s):
            types[c] = "numeric"
            continue
        nn = s.notna()
        parsed = to_numeric(s)[nn].notna().mean() if nn.any() else 0.0
        types[c] = "numeric" if parsed >= NUMERIC_PARSE_THRESHOLD else "categorical"
        notes[c] = round(float(parsed), 4)
    return types, notes


def fit_transform(train, others, ):
    """Fit imputers / encoders / scaler on train, apply to train + the other splits."""
    types, parse_share = column_types(train)
    num_cols = [c for c in train.columns if types[c] == "numeric"]
    cat_cols = [c for c in train.columns if types[c] == "categorical"]

    def numeric_part(df):
        x = pd.DataFrame({c: to_numeric(df[c]) if not pd.api.types.is_numeric_dtype(df[c]) else df[c].astype("float64")
                          for c in num_cols}, index=df.index)
        return x.replace([np.inf, -np.inf], np.nan)

    x_num = numeric_part(train)
    medians = x_num.median().fillna(0.0)               # all-NaN column -> 0
    # cells that get imputed: empty cells + junk text in numeric columns + empty cells in categorical columns
    nan_counts = {c: int(v) for c, v in x_num.isna().sum().items() if v}
    nan_counts.update({c: int(train[c].isna().sum()) for c in cat_cols if train[c].isna().any()})

    modes, encoders = {}, {}
    for c in cat_cols:
        m = train[c].mode(dropna=True)
        modes[c] = m.iloc[0] if len(m) else "missing"
        classes = sorted(train[c].fillna(modes[c]).astype(str).unique())
        encoders[c] = {v: i for i, v in enumerate(classes)}   # unseen value -> -1

    def encode(df):
        parts = [numeric_part(df).fillna(medians)]
        if cat_cols:
            cats = pd.DataFrame({c: df[c].fillna(modes[c]).astype(str).map(encoders[c]).fillna(-1).astype("float64")
                                 for c in cat_cols}, index=df.index)
            parts.append(cats)
        return pd.concat(parts, axis=1)[list(train.columns)]   # original column order

    enc_train = encode(train)
    scaler = StandardScaler().fit(enc_train)

    def finish(df):
        return pd.DataFrame(scaler.transform(encode(df)), columns=train.columns, index=df.index).astype("float32")

    state = dict(columns=list(train.columns), types=types, numeric_parse_share=parse_share, medians=medians.to_dict(),
                 modes={k: str(v) for k, v in modes.items()}, encoders=encoders, scaler=scaler)
    info = dict(n_numeric=len(num_cols), n_categorical=len(cat_cols), categorical_columns=cat_cols,
                text_columns_read_as_numeric=[c for c in num_cols if c in parse_share],
                nan_cells_before_imputation=int(sum(nan_counts.values())), columns_with_nan=nan_counts)
    return finish(train), [finish(d) for d in others], state, info


def run(key):
    cfg = SCENARIOS[key]
    print(f"\n=== {cfg['title']} ===", flush=True)
    df = read_csv(cfg["path"])
    rows_raw = len(df)
    unlabeled = df[cfg["label"]].isna()          # UAV file: corrupted tail with no label and ~1 filled cell
    n_unlabeled = int(unlabeled.sum())
    df = df[~unlabeled].copy()
    df[cfg["label"]] = df[cfg["label"]].map(canonical_label)
    raw_counts = df[cfg["label"]].value_counts().to_dict()
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"rows {rows_raw} -> dropped {n_unlabeled} unlabeled -> {len(df)} after dropping exact duplicates", flush=True)

    y_text = df.pop(cfg["label"])
    classes = sorted(y_text.unique())
    y = y_text.map({c: i for i, c in enumerate(classes)}).to_numpy()

    idx = np.arange(len(df))
    tr, tmp = train_test_split(idx, test_size=0.30, stratify=y, random_state=SEED)
    va, te = train_test_split(tmp, test_size=0.50, stratify=y[tmp], random_state=SEED)

    xtr, (xva, xte), state, info = fit_transform(df.iloc[tr], [df.iloc[va], df.iloc[te]])

    out = OUT / key
    out.mkdir(parents=True, exist_ok=True)
    split_counts = {}
    for name, x, ii in (("train", xtr, tr), ("val", xva, va), ("test", xte, te)):
        d = x.copy()
        d["label"] = y[ii].astype("int16")
        d.reset_index(drop=True).to_parquet(out / f"{name}.parquet", compression="zstd", index=False)
        split_counts[name] = {classes[k]: int(v) for k, v in zip(*np.unique(y[ii], return_counts=True))}

    state["label_classes"] = classes
    joblib.dump(state, out / "preprocessor.joblib")
    (out / "label_classes.json").write_text(json.dumps(classes, indent=2))
    (out / "feature_names.json").write_text(json.dumps(list(df.columns), indent=2))

    stats = dict(key=key, title=cfg["title"], rows_raw=rows_raw, rows_unlabeled_dropped=n_unlabeled, rows_dedup=len(df), n_features=df.shape[1],
                 raw_class_counts=raw_counts, dedup_class_counts=y_text.value_counts().to_dict(),
                 split_sizes={k: sum(v.values()) for k, v in split_counts.items()}, split_class_counts=split_counts,
                 **info)
    (out / "stats.json").write_text(json.dumps(stats, indent=2, default=str))
    print(json.dumps({k: stats[k] for k in ("rows_raw", "rows_dedup", "n_features", "split_sizes",
                                             "n_numeric", "n_categorical", "nan_cells_before_imputation")}), flush=True)
    return stats


def write_report(all_stats):
    REPORTS.mkdir(exist_ok=True)
    L = ["# Preprocessing report (auto-generated by scripts/preprocess.py)\n",
         f"Seed {SEED}. Split 70 / 15 / 15, stratified. Duplicates dropped first.\n"]
    for s in all_stats:
        k = s["key"]
        L += [f"\n## {s['title']}\n",
              f"- rows in CSV: **{s['rows_raw']:,}**; rows with no label (dropped): {s['rows_unlabeled_dropped']:,}; after also dropping exact duplicates: **{s['rows_dedup']:,}**",
              f"- features: **{s['n_features']}** ({s['n_numeric']} numeric, {s['n_categorical']} label-encoded)",
              f"- text columns that were read as numbers (>=90 % parseable): {len(s['text_columns_read_as_numeric'])}",
              f"- label-encoded columns: {', '.join(s['categorical_columns']) or 'none'}",
              f"- missing cells imputed (train split): {s['nan_cells_before_imputation']:,}",
              f"- split sizes: train {s['split_sizes']['train']:,} / val {s['split_sizes']['val']:,} / test {s['split_sizes']['test']:,}\n",
              "| class | CSV rows | after dedup | paper Table 6 | train | val | test |", "|---|--:|--:|--:|--:|--:|--:|"]
        paper = PAPER_TABLE6[k]
        for c in sorted(set(s["raw_class_counts"]) | set(paper)):
            sc = s["split_class_counts"]
            L.append(f"| {c} | {s['raw_class_counts'].get(c, 0):,} | {s['dedup_class_counts'].get(c, 0):,} | "
                     f"{paper.get(c, 0):,} | {sc['train'].get(c, 0):,} | {sc['val'].get(c, 0):,} | {sc['test'].get(c, 0):,} |")
    (REPORTS / "preprocessing_report.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    keys = sys.argv[1:] or list(SCENARIOS)
    stats = [run(k) for k in keys]
    if set(keys) == set(SCENARIOS):
        write_report(stats)
        print("\nreport written to reports/preprocessing_report.md")
