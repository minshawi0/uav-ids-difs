"""Runs all 36 cells for one seed, in the same layout as Colab notebook 3:
<base>/seed-<seed>/{full-input/<S>/<fam>/..., transfer/<S>/<fam>, difs/<S>/<method>/<fam>/...}.
Settings come from UAV_IDS_EPS, UAV_IDS_STEP, UAV_IDS_ITERS, UAV_IDS_MAX_EPOCHS. Resumable: finished parts are skipped."""
import argparse, json, os, subprocess, sys, time
p = argparse.ArgumentParser(); p.add_argument("--pay", required=True); p.add_argument("--base", required=True)
p.add_argument("--seed", type=int, default=42); p.add_argument("--skip-initial", action="store_true")
p.add_argument("--scenarios", nargs="+", default=["AP", "GCS", "UAV"]); p.add_argument("--parts", nargs="+", default=["full", "difs"])
a = p.parse_args(); K, D, S = f"{a.pay}/kaggle-packages", f"{a.pay}/difs-inputs", f"{a.pay}/scripts"
out = f"{a.base}/seed-{a.seed}"; logs = out + "/logs"; os.makedirs(logs, exist_ok=True); T0 = time.time()
def run(label, script, args):
    env = dict(os.environ, UAV_IDS_SEED=str(a.seed)); t = time.time(); print(time.strftime("%H:%M:%S"), "...", label, flush=True)
    with open(f"{logs}/{label.replace(' ', '_').replace('+', '')}.log", "a") as f:
        rc = subprocess.run([sys.executable, "-I", "-u", f"{S}/{script}"] + args, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
    print(f"    {'done' if rc == 0 else 'FAILED'} in {(time.time() - t) / 60:.1f} min (total {(time.time() - T0) / 60:.0f} min)", flush=True); return rc == 0
def bundle(s):
    b = f"{K}/{s}"; return ["--bundle", b, "--test", b + "/test-cohort.npz", "--manifest", b + "/manifest.json"]
if "full" in a.parts:
    for s in a.scenarios:
        for fam in ["FGSM", "BIM"]:
            f = fam.lower(); o = f"{out}/full-input/{s}"
            if run(f"{s} full-input {fam}", "full-input-runner.py", bundle(s) + ["--out", o, "--families", fam] + (["--skip-initial"] if a.skip_initial else [])):
                run(f"{s} full-input {fam} transfer", "transfer-scores.py", bundle(s) + ["--checkpoint", f"{o}/{f}/training/best.pt", "--family", fam, "--out", f"{out}/transfer/{s}/{f}", "--checkpoint-note", f"seed {a.seed} retrain"])
if "difs" in a.parts:
    for s in a.scenarios:
        d = f"{D}/{s}"
        for method in ["IG + FPC", "LIME + FPC"]:
            for fam in ["FGSM", "BIM"]:
                run(f"{s} DIFS {method} {fam}", "difs-robustness-runner.py", bundle(s) + ["--out", f"{out}/difs/{s}", "--features", d + "/feature_names.json", "--ig", d + "/top10.csv", "--lime", d + "/lime-top10.csv", "--methods", method, "--families", fam])
print("ALL DONE", round((time.time() - T0) / 60), "min", flush=True)
