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
