"""Checks every scored cell in <results_dir>: input hashes against the bundle manifests, clean counts, attack settings,
paired-file hashes and recounts, retrained checkpoint links and DIFS feature lists.
Usage: python verify_cells.py <results_dir> <payload_dir> [eps step iters]"""
import json, glob, os, hashlib, pandas as pd, numpy as np, sys
R = sys.argv[1]; PAY = sys.argv[2]
EPS, STEP, ITERS = (float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0.1, 0.01, 10)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
man = {s: json.load(open(f"{PAY}/kaggle-packages/{s}/manifest.json")) for s in ["AP", "UAV", "GCS"]}
lists = {(s, m): sha(f"{PAY}/difs-inputs/{s}/{f}") for s in ["AP","UAV","GCS"] for m, f in [("IG + FPC","top10.csv"),("LIME + FPC","lime-top10.csv")]}
defs = {s: sha(f"{PAY}/kaggle-packages/{s}/model_defs.py") for s in man}
rows = []; problems = []
def paired(d):
    return d + "/paired.csv" if os.path.exists(d + "/paired.csv") else d + "/paired.csv.gz"
def training_of_transfer(d):
    """The full-input training folder whose checkpoint a transfer folder scored (raw or published layout)."""
    fam, sc = os.path.basename(d), os.path.basename(os.path.dirname(d)); root = os.path.dirname(os.path.dirname(os.path.dirname(d)))
    for c in [f"{root}/full-input/{sc}/{fam}/training", f"{root}/cells/{sc}/full-input/{fam}/training"]:
        if os.path.exists(c + "/train-complete.json"): return c
for sp in sorted(glob.glob(R + "/**/summary.json", recursive=True)):
    d = os.path.dirname(sp); s = json.load(open(sp)); st = json.load(open(d + "/settings.json"))
    sc = s["scenario"]; m = man[sc]; p = []
    if s.get("scoring") == "transfer":
        if st["initial_model_sha256"] != m["model_sha256"] or st["test_sha256"] != m["test_sha256"]: p.append("model/test hash")
        if (st["epsilon"], round(st["bim_step"], 9), st["bim_iterations"]) != (EPS, round(STEP, 9), ITERS): p.append("attack settings")
        if sha(paired(d)) != s["paired_sha256"] and not paired(d).endswith(".gz"): p.append("paired hash")
        pc = pd.read_csv(paired(d)); cc = int(pc.clean_correct.sum()); ne = int(((pc.clean_correct == 1) & (pc.transfer_correct == 0)).sum())
        if len(pc) != m["test_rows"] or cc != s["clean_correct"] or ne != s["new_errors"]: p.append("recount")
        t = training_of_transfer(d)
        if t is None or json.load(open(t + "/train-complete.json"))["best_sha256"] != st["retrained_model_sha256"]: p.append("transfer checkpoint link")
        rows.append(dict(scenario=sc, family=s["family"], method="all", state="Retrained (transfer)", clean=cc, new_errors=ne, robust=s["conditional_robust_pct"], problems=";".join(p)))
        if p: problems.append((sp, p))
        continue
    if st["manifest"]["training_sha256"] != m["training_sha256"] or st["manifest"]["model_sha256"] != m["model_sha256"] or st["test_sha256"] != m["test_sha256"]: p.append("manifest/test hash")
    if st.get("model_defs_sha256") and st["model_defs_sha256"] != defs[sc]: p.append("model_defs")
    if (st["epsilon"], round(st["bim_step"], 9), st["bim_iterations"]) != (EPS, round(STEP, 9), ITERS): p.append("attack settings")
    if st.get("label_policy") != "true": p.append("label policy")
    if paired(d).endswith(".csv") and sha(paired(d)) != s["paired_sha256"]: p.append("paired hash")
    pc = pd.read_csv(paired(d))
    if len(pc) != m["test_rows"] or pc.sample_id.nunique() != m["test_rows"]: p.append("paired rows")
    cc = int(pc.clean_correct.sum()); ne = int(((pc.clean_correct == 1) & (pc.evaluated_correct == 0)).sum())
    if cc != s["clean_correct"] or ne != s["new_errors"]: p.append("recount")
    if abs(100 * (cc - ne) / cc - s["conditional_robust_pct"]) > 1e-9: p.append("robust pct")
    if s["state"] == "Initial":
        if cc != m["initial_clean_correct"]: p.append("initial clean count")
        if st["model_sha256"] != m["model_sha256"]: p.append("initial model")
    else:
        tc = json.load(open(os.path.join(os.path.dirname(d), "training", "train-complete.json")))
        if not tc.get("completed") or tc["best_sha256"] != st["model_sha256"]: p.append("retrained checkpoint link")
    if s.get("method", "all") != "all":
        if st["feature_list_sha256"] != lists[(sc, s["method"])]: p.append("feature list")
    rows.append(dict(scenario=sc, family=s["family"], method=s.get("method","all"), state=s["state"], clean=cc, new_errors=ne, robust=s["conditional_robust_pct"], problems=";".join(p)))
    if p: problems.append((sp, p))
df = pd.DataFrame(rows); print(df.to_string()); print("cells", len(df), "problems", problems)
for a in glob.glob(R + "/**/art-equivalence.json", recursive=True): print(a.split('/')[-2], json.load(open(a)))
