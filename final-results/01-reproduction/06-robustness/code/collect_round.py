"""Copies one seed of run-cells.py / notebook output into the published layout, without checkpoints:
<dst>/results/cells/<S>/{full-input|difs-ig-fpc|difs-lime-fpc}/<fam>/<state>/{summary.json,settings.json,history.csv,train-complete.json,paired.csv.gz}
<dst>/results/transfer/<S>/<fam>/... and <dst>/results/cells/<S>/art-equivalence.json.
Usage: python collect_round.py <seed_dir> <dst>"""
import gzip, os, shutil, sys
from pathlib import Path
src, dst = Path(sys.argv[1]), Path(sys.argv[2]) / "results"
def put(a, b):
    b.mkdir(parents=True, exist_ok=True)
    for f in ["summary.json", "settings.json", "history.csv", "train-complete.json"]:
        if (a / f).exists(): shutil.copy(a / f, b / f)
    if (a / "paired.csv").exists():
        with open(a / "paired.csv", "rb") as i, gzip.GzipFile(b / "paired.csv.gz", "wb", mtime=0) as o: o.write(i.read())
n = 0
for s in (src / "full-input").glob("*") if (src / "full-input").exists() else []:
    for d in s.glob("*/*"):
        if (d / "settings.json").exists(): put(d, dst / "cells" / s.name / "full-input" / d.parent.name / d.name); n += 1
for s in (src / "difs").glob("*") if (src / "difs").exists() else []:
    if (s / "art-equivalence.json").exists(): (dst / "cells" / s.name).mkdir(parents=True, exist_ok=True); shutil.copy(s / "art-equivalence.json", dst / "cells" / s.name / "art-equivalence.json")
    for d in s.glob("*/*/*"):
        if (d / "settings.json").exists(): put(d, dst / "cells" / s.name / f"difs-{d.parent.parent.name}" / d.parent.name / d.name); n += 1
for d in (src / "transfer").glob("*/*") if (src / "transfer").exists() else []:
    put(d, dst / "transfer" / d.parent.name / d.name); n += 1
print(n, "folders copied")
