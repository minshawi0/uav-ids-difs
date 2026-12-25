# Access Point (UAV2-IDS), Round 2.
# Code copied unchanged from final-results/01-reproduction/01-access-point/round-2/AP-Round-2.ipynb
# Each "# %%" block is one notebook cell. To run it, open that notebook in Colab with a GPU.

# %% [markdown]
# ## 1. Check the runtime
# Run this cell to confirm the device. Training starts only in section 4.

# %%
import torch
print("AP Round 2 | 70% training | 10% validation | 20% testing")
print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU selected")

# %% [markdown]
# ## 2. Load the code
# This defines the Round 1 parsing, CNN and verification functions. No settings to change.

# %%
"""Stateless CSV parsing and train-fitted transforms for UAV-NIDD."""

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler

CLOCKS = {
    "frame.number",
    "frame.time_relative",
    "frame.time_epoch",
    "radiotap.channel.flags.cck",  # contains elapsed seconds in this export
    "radiotap.mactime",
    "radiotap.rxflags",
    "radiotap.timestamp.ts",
    "wlan_radio.timestamp",
    "wlan_radio.start_tsf",
    "wlan_radio.end_tsf",
    "tcp.ack",
}  # contains TSF-sized values
ID_COLUMNS = CLOCKS | {
    "ip.dst",
    "ip.src",
    "wlan.seq",
    "wlan.tag",
    "wlan.bssid",
    "wlan.sa",
    "wlan.da",
    "wlan.ra",
    "wlan.ta",
    "eth.src",
    "eth.dst",
    "wlan_radio.data_rate",
    "http.host",
    "http.last_modified",
    "http.location",
    "http.file_data",
    "http.date",
    "eapol.keydes.replay_counter",
}
UNSAFE = {
    "arp",
    "ip.ttl",
    "ip.proto",
    "arp.hw.type",
    "data.len",
    "icmpv6.mldr.nb_mcast_records",
}  # addresses or prose in numeric slots


def to_numeric(s):
    if pd.api.types.is_numeric_dtype(s):
        return s.astype(float).replace([np.inf, -np.inf], np.nan)
    s = s.astype("string").str.strip()
    n = pd.to_numeric(s, errors="coerce").astype(float)
    other = s[n.isna() & s.notna()]
    if len(other):
        hexes = other[other.str.fullmatch(r"0[xX][\da-fA-F]{1,16}")]
        n.loc[hexes.index] = hexes.map({v: int(v, 16) for v in hexes.unique()})
        # Only unambiguous unit suffixes. Never extract digits from addresses.
        units = other.str.extract(r"^([-+]?\d+(?:\.\d+)?)\s+(?:bytes?|dBm)$", expand=False).dropna()
        n.loc[units.index] = units.astype(float)
    return n.replace([np.inf, -np.inf], np.nan)


def parse_all(df, keep_ids=False):
    parsed, log, cats = {}, {}, []
    for c, s in df.items():
        n = to_numeric(s)
        bad = int(s.count() - n.count())
        share = float(n.count() / max(1, s.count()))
        reason = None
        if not keep_ids:
            if c in ID_COLUMNS or "mac_addr" in c:
                reason = "identifier, clock or shifted address"
            elif c in UNSAFE or share < 0.90:
                reason = "unreliable numeric field in capture export"
        log[c] = {
            "parse_share": share,
            "junk": bad,
            "missing": int(s.isna().sum()),
            "near_threshold": 0.85 <= share <= 0.95,
            "consider_indicator": bool(n.isna().mean() > 0.01),
            "dropped": reason,
        }
        if reason:
            continue
        if share < 0.90:
            cats.append(c)
            parsed[c] = s.astype("string").str.strip()
        else:
            parsed[c] = n.mask(n == 0, 0.0)  # normalize signed zero before hashing
    return pd.DataFrame(parsed), log, cats


class Preprocessor:
    def __init__(self, state):
        self.state = state

    @classmethod
    def load(cls, path):
        return cls(joblib.load(path))

    @classmethod
    def fit(cls, train, cats):
        nums = [c for c in train if c not in cats]
        state = {
            "columns": list(train),
            "numeric": nums,
            "sklearn_version": sklearn.__version__,
            "medians": train[nums].median().fillna(0.0).to_dict(),
            "modes": {},
            "encoders": {},
        }
        for c in cats:
            modes = train[c].mode()
            mode = modes.iloc[0] if len(modes) else "missing"
            state["modes"][c] = mode
            state["encoders"][c] = {
                v: i for i, v in enumerate(sorted(train[c].fillna(mode).unique()))
            }
        obj = cls(state)
        state["scaler"] = StandardScaler().fit(obj.encode(train))
        return obj

    def encode(self, parsed):
        s = self.state
        x = parsed[s["numeric"]].fillna(s["medians"])
        for c, enc in s["encoders"].items():
            x[c] = parsed[c].fillna(s["modes"][c]).map(enc).fillna(-1).astype(float)
        return x[s["columns"]]

    def standardize(self, parsed):
        z = self.state["scaler"].transform(self.encode(parsed)).astype("float32")
        if not np.isfinite(z).all():
            raise ValueError("non-finite model input")
        return pd.DataFrame(z, index=parsed.index, columns=self.state["columns"])

    def transform(self, raw_df):
        parsed = {
            c: raw_df[c].astype("string").str.strip()
            if c in self.state["encoders"]
            else to_numeric(raw_df[c])
            for c in self.state["columns"]
        }
        return self.standardize(pd.DataFrame(parsed))

    def inverse_numeric(self, Xz):
        s = self.state
        x = s["scaler"].inverse_transform(np.asarray(Xz, dtype=float))
        return pd.DataFrame(x, columns=s["columns"])[s["numeric"]]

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
        "round": 2, "split_percent": [70, 10, 20], "scenario": key,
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
    rows = [
        ["Paper (Table 10)", *PAPER[key]],
        ["AP Round 1 (15% test)", 94686, 0.96851699300847, 0.969900174548426],
    ]
    rows.append(
        [
            f"AP Round 2 (best epoch {best_epoch})",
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



from sklearn.model_selection import train_test_split
from urllib.request import urlretrieve

def prepare_ap(work):
    csv_name = "Access Point Case2 Label.csv"
    archive = work / "ap.zip"
    url = "https://raw.githubusercontent.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset/main/Access%20Point%20Case2%20Label.zip"
    print("Downloading the AP archive...",flush=True)
    urlretrieve(url,archive)
    with zipfile.ZipFile(archive) as z:
        raw_file = Path(z.extract(csv_name,work))
    expected = "0bb302fc1aeea8b0087adfbd8b11f4d1a7b58ff32da1a9e0df6ca9b93f89f603"
    if sha(raw_file)!=expected:
        raise ValueError("AP source has changed. Stop and check the dataset version.")
    raw=read_csv(raw_file)
    y=raw.pop("Normal").dropna().map(canonical_label)
    parsed, log, cats=parse_all(raw.loc[y.index],True)
    y=y[~hashes(parsed.assign(label=y)).duplicated()]
    parsed=parsed.loc[y.index]
    classes=sorted(y.unique())
    if len(y)!=631239 or len(parsed.columns)!=50 or len(classes)!=11:
        raise ValueError("Unexpected AP data")
    pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
    train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
    train,val,test=map(np.sort,(train,val,test))
    target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
    if y.loc[test].value_counts().reindex(classes).tolist()!=target:
        raise ValueError("Class counts differ from Table 10.")
    path=work/"ap"/"keep-ids"
    path.mkdir(parents=True)
    obj=Preprocessor.fit(parsed.loc[train],cats)
    labels=y.map(dict(zip(classes,range(len(classes)))))
    frames,support,seen={},{},set()
    for name,idx in zip(["train","val","test"],[train,val,test]):
        z=obj.standardize(parsed.loc[idx])
        if name=="train":
            for i in range(0,len(idx),40000):
                ids=idx[i:i+40000]
                np.testing.assert_allclose(obj.transform(raw.loc[ids]),z.loc[ids],rtol=0,atol=1e-5)
        z["label"]=labels.loc[idx]
        h=set(hashes(z))
        if seen.intersection(h):
            raise ValueError("Duplicate input and label across partitions")
        seen.update(h)
        z.to_parquet(path/(name+".parquet"),index=False)
        np.save(path/(name+"_rows.npy"),idx)
        support[name]=y.loc[idx].value_counts().to_dict()
        frames[name]=z
    joblib.dump(obj.state,path/"preprocessor.joblib")
    save(path/"label_classes.json",classes)
    save(path/"feature_names.json",list(parsed))
    stats=dict(schema=2,key="ap",seed=42,split="random",keep_ids=True,round=2,
               rows_saved={k:len(v) for k,v in frames.items()},support=support,
               input_sha256=expected,columns=log,categorical_columns=cats,
               sha256={f.name:sha(f) for f in path.iterdir()},
               overlap=overlap(frames["train"],frames["test"]))
    save(path/"stats.json",stats)
    print(stats["rows_saved"])
    print("All 11 test counts match Table 10. No identical input-label pairs cross splits.")
    return work

# %% [markdown]
# ## 3. Prepare AP and verify the split
# This checks the original CSV, removes duplicates, splits the rows and fits the preprocessing on training data. Expect 441,867 training, 63,124 validation and 126,248 test rows.

# %%
work = Path(tempfile.mkdtemp(prefix="ap-round2-"))
root = prepare_ap(work)
print("Ready for AP training.")

# %% [markdown]
# ## 4. Train and compare
# Use the Table 8 settings. Training can stop before epoch 20 if validation loss stops improving. Only the selected checkpoint is evaluated on the test set.

# %%
from uuid import uuid4
out = work / ("ap-round2-table8-" + uuid4().hex[:8])
table = run(root, out, "ap", "keep-ids", "table8")
display(table.style.format({"accuracy":"{:.2%}", "macro_f1":"{:.2%}"}))
display(pd.read_csv(out / "classes.csv"))

# %% [markdown]
# ## 5. Save Round 2
# Download the new ZIP before leaving Colab. It includes the model, training history, scores, comparison chart, fitted preprocessing state and exact row indices.

# %%
import matplotlib.pyplot as plt
from IPython.display import Image, display
from pathlib import Path
import sys
path = root / "ap" / "keep-ids"
for item in path.iterdir():
    if item.suffix != ".parquet":
        shutil.copy2(item, out / item.name)
history = pd.read_csv(out / "learning.csv")
fig, ax = plt.subplots(1,2,figsize=(12,4),layout="constrained")
ax[0].plot(history.epoch,history.val_loss,"o-",color="#137864")
ax[0].set(xlabel="Epoch",ylabel="Validation loss",title="AP Round 2")
table.set_index("source")[["accuracy","macro_f1"]].plot.barh(ax=ax[1],color=["#155477","#d88835"])
ax[1].set(xlim=(0,1),ylabel="",title="Access Point · different test sets")
ax[1].legend(loc="upper center",bbox_to_anchor=(.5,-.1),ncol=2)
fig.savefig(out/"comparison.png",dpi=130)
plt.close(fig)
display(Image(filename=str(out/"comparison.png")))
result = shutil.make_archive(str(Path.cwd()/out.name),"zip",out)
print("Saved",result)
if "google.colab" in sys.modules:
    from google.colab import files
    files.download(result)
