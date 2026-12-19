"""Charts for the Part A PDF. Usage: charts.py <repo> <outdir>"""
import sys, json
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

repo = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
A = repo / "final-results/01-reproduction"; R = A / "06-robustness"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#888", "axes.titleweight": "bold", "axes.titlesize": 10})
NAVY, BLUE, TEAL, AMBER, RED, GREY, PURPLE = "#1f3a5f", "#3b6fd8", "#1a9e77", "#f0a500", "#d9534f", "#9aa5b1", "#7b5ea7"
SC = ["UAV", "AP", "GCS"]; LBL = {"UAV": "UAV (UAV1)", "AP": "Access Point (UAV2)", "GCS": "GCS (UAV3)"}

def save(fig, name):
    fig.savefig(out / name, dpi=200, bbox_inches="tight"); plt.close(fig)

# 1. Pipeline diagram
fig, ax = plt.subplots(figsize=(10, 2.6)); ax.axis("off"); ax.set_xlim(-1.5, 100.5); ax.set_ylim(0, 30)
steps = [("Raw traffic\n3 datasets", GREY), ("Clean &\nstandardise", BLUE), ("Train 1D CNN\n(Tables 9–11)", BLUE),
         ("Rank features\nIG / LIME + FPC\n(Figs 9–11)", TEAL), ("Attack\nFGSM / BIM\n(Tables 12–17)", AMBER),
         ("Retrain with\nattacked\ncopies", PURPLE), ("Re-score &\nsummarise\n(Tables 18–19)", NAVY)]
w, gap = 12.2, 2.1
for i, (t, c) in enumerate(steps):
    x = i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 6), w, 18, boxstyle="round,pad=0.4,rounding_size=2", fc=c, ec="none", alpha=0.92))
    ax.text(x + w / 2, 15, t, ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((x + w + 0.3, 15), (x + w + gap - 0.3, 15), arrowstyle="-|>", mutation_scale=10, color="#555"))
save(fig, "pipeline.png")

# 2. Clean CNN: local vs paper
clean = pd.DataFrame([("UAV", 96.28, 96.00, 85.97, 86.00), ("AP", 95.99, 96.00, 94.63, 97.00), ("GCS", 90.33, 94.00, 67.36, 62.00)],
                     columns=["s", "acc", "pacc", "f1", "pf1"])
fig, axs = plt.subplots(1, 2, figsize=(9, 2.9))
for ax, (a, b, t) in zip(axs, [("acc", "pacc", "Accuracy (%)"), ("f1", "pf1", "Macro F1 (%)")]):
    x = np.arange(3)
    ax.bar(x - 0.2, clean[b], 0.38, color=GREY, label="Paper"); ax.bar(x + 0.2, clean[a], 0.38, color=BLUE, label="Ours")
    for i, r in clean.iterrows():
        ax.text(i - 0.2, r[b] + 0.6, f"{r[b]:.1f}", ha="center", fontsize=7.5, color="#444")
        ax.text(i + 0.2, r[a] + 0.6, f"{r[a]:.1f}", ha="center", fontsize=7.5, color=NAVY, fontweight="bold")
    ax.set_xticks(x, [LBL[s] for s in clean.s], fontsize=7.8); ax.set_ylim(50, 102); ax.set_title(t)
fig.legend(*axs[0].get_legend_handles_labels(), frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 0.98))
save(fig, "clean.png")

# 3. Run-to-run variation (AP seeds, GCS rounds)
ap = pd.read_csv(A / "01-access-point/all-runs.csv"); gcs = pd.read_csv(A / "03-gcs/all-runs.csv")
fig, axs = plt.subplots(1, 2, figsize=(9, 2.8), gridspec_kw={"width_ratios": [1, 1.6]})
axs[0].bar(range(len(ap)), ap.accuracy * 100, color=[BLUE if r == "Round 2" else GREY for r in ap.run])
axs[0].set_xticks(range(len(ap)), ap.run, rotation=30, ha="right", fontsize=7.5); axs[0].set_ylim(90, 98); axs[0].set_title("Access Point · accuracy per run (%)")
for i, v in enumerate(ap.accuracy * 100): axs[0].text(i, v + 0.1, f"{v:.2f}", ha="center", fontsize=7)
lab = [f"R{r.round} {r.trial}" for r in gcs.itertuples()]
cols = [RED if t == "42b" else (BLUE if t == "42a" else GREY) for t in gcs.trial]
axs[1].bar(range(len(gcs)), gcs.accuracy * 100, color=cols)
axs[1].set_xticks(range(len(gcs)), lab, rotation=30, ha="right", fontsize=7.5); axs[1].set_ylim(50, 100); axs[1].set_title("GCS · accuracy per run (%)")
for i, v in enumerate(gcs.accuracy * 100): axs[1].text(i, v + 0.8, f"{v:.1f}", ha="center", fontsize=7)
axs[1].annotate("same seed,\n26.7-point gap", xy=(6, 64), xytext=(7.3, 90), fontsize=7.5, color=RED, arrowprops=dict(arrowstyle="->", color=RED))
save(fig, "variation.png")

# 4. Attack explainer: full-input vs DIFS box
fig, axs = plt.subplots(1, 2, figsize=(9, 3))
rng = np.random.default_rng(0)
for ax, title, difs in [(axs[0], "Full-input attack: every feature moves", False), (axs[1], "DIFS attack: only top-10 features move,\nand only inside the class's normal range", True)]:
    n = 16; base = rng.uniform(0.25, 0.75, n); ax.set_title(title, fontsize=9)
    sel = set(rng.choice(n, 5, replace=False)) if difs else set(range(n))
    for i in range(n):
        ax.plot([i, i], [base[i] - 0.1, base[i] + 0.1], color="#d0d6de", lw=6, solid_capstyle="butt")
        if difs and i in sel: ax.plot([i, i], [base[i] - 0.06, base[i] + 0.06], color=TEAL, lw=6, alpha=0.5, solid_capstyle="butt")
        ax.scatter(i, base[i], color=GREY, s=14, zorder=3)
        if i in sel:
            d = rng.choice([-1, 1]) * (0.06 if difs else 0.1); ax.annotate("", xy=(i, base[i] + d), xytext=(i, base[i]), arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
    ax.set_xticks([]); ax.set_yticks([]); ax.set_ylim(0, 1); ax.set_xlabel("input features")
axs[0].text(0, 0.05, "grey band = ±ε around the original value", fontsize=7.5, color="#555")
axs[1].text(0, 0.05, "green band = class mean ± 1 std (∩ ±ε)", fontsize=7.5, color=TEAL)
save(fig, "attacks.png")

# 5. Rounds comparison: Initial full-input robust, paper vs r1 vs r2 ; and retrained transfer vs white-box
def load(rd):
    p = R / rd / "results/table-12-17.csv"; return pd.read_csv(p) if p.exists() else None
r1, r2 = load("round-1-eps-0.1"), load("round-2-eps-0.03")
def key(t): return t.scenario + " " + t.family + ("" if t.method == "all" else " · " + t.method.replace(" + FPC", ""))
def initial_compare(method_all, name, title):
    fig, ax = plt.subplots(figsize=(9, 2.9))
    sub = r1[(r1.state == "Initial") & ((r1.method == "all") if method_all else (r1.method != "all"))].copy()
    sub["k"] = sub.apply(key, axis=1); sub = sub.sort_values(["scenario", "method", "family"])
    x = np.arange(len(sub)); ax.bar(x - 0.27, sub.paper_robust_pct, 0.26, color=GREY, label="Paper")
    ax.bar(x, sub.primary_robust_pct, 0.26, color=AMBER, label="Round 1 · ε = 0.1")
    if r2 is not None:
        m = r2.set_index(["table", "scenario", "family", "method", "state"]).primary_robust_pct
        v = [m.get((r.table, r.scenario, r.family, r.method, r.state), np.nan) for r in sub.itertuples()]
        ax.bar(x + 0.27, v, 0.26, color=BLUE, label="Round 2 · ε = 0.03")
    ax.set_xticks(x, sub.k, rotation=30, ha="right", fontsize=7.5); ax.set_ylim(40 if method_all else 85, 101)
    ax.set_ylabel("conditional robust %"); ax.set_title(title, y=1.13); ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5)
    save(fig, name)
initial_compare(True, "initial-full.png", "Before retraining · full-input attacks (Tables 12–14)")
initial_compare(False, "initial-difs.png", "Before retraining · DIFS attacks (Tables 15–17)")

t = r2 if r2 is not None else r1
sub = t[t.state == "Retrained"].copy(); sub["k"] = sub.apply(key, axis=1); sub = sub.sort_values(["scenario", "method", "family"])
fig, ax = plt.subplots(figsize=(9, 3.2)); x = np.arange(len(sub))
ax.bar(x - 0.27, sub.paper_robust_pct, 0.26, color=GREY, label="Paper")
ax.bar(x, sub.transfer_robust_pct, 0.26, color=TEAL, label="Ours · transfer (paper's method)")
ax.bar(x + 0.27, sub.whitebox_robust_pct, 0.26, color=RED, label="Ours · white-box (stronger test)")
ax.set_xticks(x, sub.k, rotation=35, ha="right", fontsize=7.2); ax.set_ylim(0, 105); ax.set_ylabel("conditional robust %")
ax.set_title("After retraining · two ways to attack the hardened model", y=1.13); ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5)
save(fig, "retrained.png")

# 6. Clean accuracy before and after retraining (round 2 or 1)
sub = t.copy(); sub["k"] = sub.apply(key, axis=1)
piv = sub.pivot_table(index="k", columns="state", values="clean_pct").dropna()
piv = piv.loc[sorted(piv.index, key=lambda s: (s.split()[0], s))]
fig, ax = plt.subplots(figsize=(9, 3.1)); x = np.arange(len(piv))
ax.bar(x - 0.2, piv["Initial"], 0.38, color=BLUE, label="Before retraining"); ax.bar(x + 0.2, piv["Retrained"], 0.38, color=PURPLE, label="After retraining")
for i, (a, b) in enumerate(zip(piv["Initial"], piv["Retrained"])):
    if a - b > 5: ax.text(i + 0.2, b + 1, f"−{a - b:.0f}", ha="center", fontsize=7.5, color=RED, fontweight="bold")
ax.set_xticks(x, piv.index, rotation=35, ha="right", fontsize=7.2); ax.set_ylim(40, 101); ax.set_ylabel("clean accuracy %")
ax.set_title("Clean accuracy before and after retraining", y=1.13); ax.legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5)
save(fig, "clean-retrain.png")

# 7. Missing-data supplementary
fig, ax = plt.subplots(figsize=(6, 2.6))
for f, c, n in [(A / "05-robustness/01-access-point/colab/summary.csv", BLUE, "Access Point"), (A / "05-robustness/02-uav/reference-summary.csv", TEAL, "UAV")]:
    d = pd.read_csv(f); ax.plot(d.missing_pct, d.accuracy * 100, "-o", color=c, label=n + " accuracy"); ax.plot(d.missing_pct, d.macro_f1 * 100, "--o", color=c, alpha=0.6, label=n + " macro F1")
ax.set_xlabel("extra missing cells (%)"); ax.set_ylabel("%"); ax.set_title("Supplementary · missing readings"); ax.legend(frameon=False, fontsize=7)
save(fig, "missing.png")
print("charts ok", sorted(p.name for p in out.iterdir()))
