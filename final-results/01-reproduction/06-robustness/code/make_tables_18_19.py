"""Rebuilds the paper's Tables 18 and 19 from one round's measured cells.

Usage: python make_tables_18_19.py <round_dir> <label>
Reads <round_dir>/results/table-12-17.csv and the training histories and summaries under <round_dir>/results/cells.
Prints Markdown. No checkmarks are invented: the paper gives no thresholds for Table 18, so our columns show numbers."""
import glob, json, sys
from pathlib import Path
import pandas as pd

rd = Path(sys.argv[1]); label = sys.argv[2]
t = pd.read_csv(rd / "results" / "table-12-17.csv")
NAME = {"UAV": "UAV1", "AP": "UAV2", "GCS": "UAV3"}
T18 = [("UAV", "FGSM", "LIME + FPC", "✓ ✓ ✓"), ("UAV", "BIM", "LIME + FPC", "✓ ✓ ✓"), ("AP", "FGSM", "LIME + FPC", "✓ ✓ ✓"),
       ("AP", "BIM", "IG + FPC", "✓ ✓ ✓"), ("GCS", "FGSM", "IG + FPC", "✓ ✓ ✓"), ("GCS", "BIM", "IG + FPC", "× ✓ ✓"), ("GCS", "BIM", "LIME + FPC", "× ✓ ✓")]
def cell(s, f, m, st):
    r = t[(t.scenario == s) & (t.family == f) & (t.method == m) & (t.state == st)]
    return r.iloc[0] if len(r) else None
def n(v, d=2):
    return "" if v is None or pd.isna(v) else f"{v:.{d}f}"
out = [f"### Table 18 · {label}", "",
       "The paper marks seven Retrained configurations against three criteria but doesn't state the thresholds, so we show the measured numbers beside the paper's marks and assign no marks of our own.", "",
       "| Configuration | Paper marks (clean · robust · low ASR) | Paper clean | Our clean | Paper robust | Our robust (transfer) | Our ASR (transfer) | Our robust (white-box) |",
       "|---|:---:|---:|---:|---:|---:|---:|---:|"]
for s, f, m, marks in T18:
    r = cell(s, f, m, "Retrained")
    asr = None if r is None or pd.isna(r.primary_robust_pct) else 100 - r.primary_robust_pct
    out.append(f"| {NAME[s]} ({s}) {f} {m} | {marks} | {n(r.paper_clean_pct)} | {n(r.clean_pct)} | {n(r.paper_robust_pct)} | {n(r.primary_robust_pct)} | {n(asr)} | {n(r.whitebox_robust_pct)} |")
dr = t[(t.method != "all") & (t.state == "Retrained")]
di = t[(t.method != "all") & (t.state == "Initial")]
drop = []
for r in dr.itertuples():
    i = di[(di.scenario == r.scenario) & (di.family == r.family) & (di.method == r.method)].iloc[0]
    drop.append(i.clean_pct - r.clean_pct)
sec = {}
for h in glob.glob(str(rd / "results" / "cells" / "*" / "*" / "*" / "training" / "history.csv")):
    p = Path(h).parts; sec.setdefault((p[-5], "full" if p[-4] == "full-input" else "difs"), []).append(pd.read_csv(h).seconds.mean())
speed = []
for s in ["UAV", "AP", "GCS"]:
    if (s, "full") in sec and (s, "difs") in sec:
        a = sum(sec[(s, "full")]) / len(sec[(s, "full")]); b = sum(sec[(s, "difs")]) / len(sec[(s, "difs")]); speed.append(f"{s} {a / b:.2f}×")
widths = {"UAV": 44, "AP": 50, "GCS": 84}
out += ["", f"### Table 19 · {label}", "",
        "| Metric | Paper expected | Paper observed | Our observation | Evidence |", "|---|---|---|---|---|",
        f"| Robust accuracy (Retrained, DIFS) | Increase | 99%+ | {n(dr.primary_robust_pct.min())}–{n(dr.primary_robust_pct.max())}% by transfer; {n(dr.whitebox_robust_pct.min())}–{n(dr.whitebox_robust_pct.max())}% white-box | 12 Retrained DIFS cells |",
        f"| ASR reduction | Decrease | Near-zero | transfer ASR {n(100 - dr.primary_robust_pct.max())}–{n(100 - dr.primary_robust_pct.min())}%, against Initial ASR {n(100 - di.whitebox_robust_pct.max())}–{n(100 - di.whitebox_robust_pct.min())}% | same cells |",
        f"| Efficiency | Improve | 4–8× speedup | retraining time per epoch, full-input ÷ DIFS: {', '.join(speed) or 'not measured'}. Our CNN still reads every input, so DIFS only changes which features the attack moves. | training histories |",
        f"| Clean accuracy | Slight decrease | 0–2% drop | Initial − Retrained clean accuracy: {min(drop):+.2f} to {max(drop):+.2f} points (positive = drop) | 12 DIFS cell pairs |",
        f"| Interpretability | Improve | 10 vs 45–85 features | 10 ranked features against {widths['UAV']}, {widths['AP']} and {widths['GCS']} model inputs. A shorter list alone doesn't establish better interpretability. | DIFS top-10 lists |"]
print("\n".join(out))
