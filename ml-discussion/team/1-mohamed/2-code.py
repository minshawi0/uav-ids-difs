"""Mohamed: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. Fix the label names
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 204-208
# ======================================================================
def canonical_label(v):
    k = str(v).strip().lower()
    if k not in LABEL_MAP:
        raise ValueError(f"unknown label {v!r} - add it to LABEL_MAP")
    return LABEL_MAP[k]


# ======================================================================
# 2. Turn text into numbers
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 70-82
# ======================================================================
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


# ======================================================================
# 3. Remove duplicates
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 481-484
# ======================================================================
y=raw.pop("Label").dropna().map(canonical_label)
parsed, log, cats=parse_all(raw.loc[y.index],True)
y=y[~hashes(parsed.assign(label=y)).duplicated()]
parsed=parsed.loc[y.index]


# ======================================================================
# 4. Split 70/10/20
# From: ml-discussion/cnn/AP-UAV2/2-ap_round2_cnn.py, lines 474-479
# ======================================================================
pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
train,val,test=map(np.sort,(train,val,test))
target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
if y.loc[test].value_counts().reindex(classes).tolist()!=target:
    raise ValueError("Class counts differ from Table 10.")


# ======================================================================
# 5. Learn from training rows only
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 123-143
# ======================================================================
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


# ======================================================================
# 6. Fill, encode and scale
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 145-156
# ======================================================================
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
