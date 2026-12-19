"""Transfer scoring for a hardened full-input checkpoint: adversarial inputs are crafted with ART against the
frozen initial model (original-best.pt) and replayed against the retrained checkpoint. Same denominators as the
white-box runner (rows the retrained model classifies correctly when clean). Epsilon from UAV_IDS_EPS (default 0.1)."""
import argparse, json, importlib.util, os, time
from pathlib import Path
import numpy as np, pandas as pd, torch
here = Path(__file__).parent
spec = importlib.util.spec_from_file_location("fir", here / "full-input-runner.py"); fir = importlib.util.module_from_spec(spec); spec.loader.exec_module(fir)
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--bundle", type=Path, required=True); p.add_argument("--test", type=Path, required=True)
p.add_argument("--manifest", type=Path, required=True); p.add_argument("--checkpoint", type=Path, required=True)
p.add_argument("--family", choices=["FGSM", "BIM"], required=True); p.add_argument("--out", type=Path, required=True)
p.add_argument("--checkpoint-note", default="")
a = p.parse_args(); m = json.loads(a.manifest.read_text())
for path, key in [(a.bundle / "original-best.pt", "model_sha256"), (a.test, "test_sha256")]:
    if fir.digest(path) != m[key]: raise ValueError(f"SHA mismatch: {path}")
torch.set_num_threads(os.cpu_count() or 4)
dev = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
f = fir.load_architecture(a.bundle)
init = fir.load_net(f, m, a.bundle / "original-best.pt", dev); hard = fir.load_net(f, m, a.checkpoint, dev)
a.out.mkdir(parents=True, exist_ok=True)
cfg = dict(scenario=m["scenario"], protocol="independent offline full-input transfer (crafted on initial model, scored on retrained)",
           family=a.family, state="Retrained", epsilon=fir.EPS, bim_step=fir.STEP, bim_iterations=fir.ITERS, label_policy="true",
           initial_model_sha256=m["model_sha256"], retrained_model_sha256=fir.digest(a.checkpoint), checkpoint_note=a.checkpoint_note,
           test_sha256=m["test_sha256"], torch=str(torch.__version__), device=torch.cuda.get_device_name(0) if dev.type == "cuda" else "cpu")
fir.fixed_json(a.out / "settings.json", cfg)
if (a.out / "summary.json").exists(): print("SKIP", a.out); raise SystemExit
tick = time.monotonic()
with np.load(a.test, allow_pickle=False) as d:
    x, y = fir.check_arrays(d["x"], d["y"], m["test_rows"], m); ids = d["sample_id"]
clean = fir.predict(hard, x, dev) == y
atk = fir.attack_for(init, m, a.family); ev = np.zeros(len(y), dtype=bool)
for s, e, chunk in fir.augmented_chunks(x, y, atk, m, f"{a.family} transfer"):
    ev[s:e] = fir.predict(hard, chunk, dev) == y[s:e]
c = int(clean.sum()); lost = int((clean & ~ev).sum())
pd.DataFrame(dict(sample_id=ids, clean_correct=clean.astype(int), transfer_correct=ev.astype(int))).to_csv(a.out / "paired.csv", index=False)
s = dict(scenario=m["scenario"], family=a.family, method="all", state="Retrained", scoring="transfer", paired_n=len(y), clean_correct=c,
         new_errors=lost, clean_pct=100 * c / len(y), conditional_robust_pct=100 * (c - lost) / c, asr_pct=100 * lost / c,
         unconditional_pct=100 * ev.mean(), seconds=time.monotonic() - tick, paired_sha256=fir.digest(a.out / "paired.csv"))
fir.atomic_json(a.out / "summary.json", s); print(json.dumps(s, indent=2))
