"""Builds the 36-cell comparison table, a Markdown version and the figures for one robustness round.

Usage: python make_report.py <round_dir> [--overrides overrides.csv]
<round_dir>/results must hold cells/<S>/{full-input|difs-ig-fpc|difs-lime-fpc}/<fam>/<state>/summary.json and,
for full-input Retrained cells, transfer/<S>/<fam>/summary.json. Writes <round_dir>/results/table-12-17.csv,
<round_dir>/TABLES.md and <round_dir>/figures/*.png. Published values come from ../independent/tables-12-17.csv."""
import argparse, json, os
from pathlib import Path
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent.parent / "independent" / "tables-12-17.csv"
SLUG = {"all": "full-input", "IG + FPC": "difs-ig-fpc", "LIME + FPC": "difs-lime-fpc"}
TABLE = {("UAV", "all"): 12, ("AP", "all"): 13, ("GCS", "all"): 14, ("UAV", "d"): 15, ("AP", "d"): 16, ("GCS", "d"): 17}
C_PAPER, C_WB, C_TR = "#9e9e9e", "#3b6fd8", "#1a9e77"

def load(p):
    return json.load(open(p)) if p.exists() else None

def build(round_dir, overrides=None):
    res = round_dir / "results"; paper = pd.read_csv(PAPER); rows = []
    for _, r in paper.iterrows():
        cell = res / "cells" / r.scenario / SLUG[r.method] / r.family.lower() / r.state.lower()
        s = load(cell / "summary.json"); d = dict(table=r.table, scenario=r.scenario, family=r.family, method=r.method, state=r.state,
             paper_clean_pct=r.published_clean_pct, paper_robust_pct=r.published_robust_pct)
        if s:
            d.update(clean_pct=s["clean_pct"], whitebox_robust_pct=s["conditional_robust_pct"], whitebox_asr_pct=s["asr_pct"],
                     clean_correct=s["clean_correct"], paired_n=s["paired_n"], source=str(cell.relative_to(round_dir)))
            if s.get("transfer_conditional_robust_pct") is not None: d["transfer_robust_pct"] = s["transfer_conditional_robust_pct"]
        if r.state == "Retrained" and r.method == "all":
            t = load(res / "transfer" / r.scenario / r.family.lower() / "summary.json")
            if t: d["transfer_robust_pct"] = t["conditional_robust_pct"]
        rows.append(d)
    df = pd.DataFrame(rows)
    if overrides is not None:
        for _, o in pd.read_csv(overrides).iterrows():
            m = (df.scenario == o.scenario) & (df.family == o.family) & (df.method == o.method) & (df.state == o.state)
            for c in o.index:
                if c not in ("scenario", "family", "method", "state") and pd.notna(o[c]): df.loc[m, c] = o[c]
    # Primary score: Initial = white-box; Retrained = transfer (the paper's Section 4.5 protocol), white-box kept as supplementary.
    df["primary_robust_pct"] = df.apply(lambda r: r.get("transfer_robust_pct") if r.state == "Retrained" else r.get("whitebox_robust_pct"), axis=1)
    df["delta_clean_pp"] = df.clean_pct - df.paper_clean_pct
    df["delta_primary_pp"] = df.primary_robust_pct - df.paper_robust_pct
    return df

def flag(v):
    if pd.isna(v): return "⚪"
    v = abs(v); return "🟢" if v <= 2 else ("🟡" if v <= 5 else "🔴")

def f(v, nd=2):
    return "" if pd.isna(v) else f"{v:.{nd}f}"

def markdown(df):
    out = ["| Table | Scenario | Attack | Features | Model | Paper clean | Our clean | Paper robust | **Our robust** | Δ robust (pp) | White-box robust |", "|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in df.itertuples():
        wb = f(r.whitebox_robust_pct) if r.state == "Retrained" else "same"
        feat = "all inputs" if r.method == "all" else r.method
        out.append(f"| {r.table} | {r.scenario} | {r.family} | {feat} | {r.state} | {f(r.paper_clean_pct)} | {f(r.clean_pct)} | {f(r.paper_robust_pct)} | **{f(r.primary_robust_pct)}** | {flag(r.delta_primary_pp)} {'' if pd.isna(r.delta_primary_pp) else f'{r.delta_primary_pp:+.2f}'} | {wb} |")
    return "\n".join(out)

def figures(df, outdir, title):
    outdir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    for name, sub, ttl in [("robust-full-input.png", df[df.method == "all"], "Tables 12–14 · full-input attacks"),
                           ("robust-difs.png", df[df.method != "all"], "Tables 15–17 · DIFS-constrained attacks")]:
        sub = sub.reset_index(drop=True); n = len(sub); fig, ax = plt.subplots(figsize=(max(9, n * 0.75), 4.6))
        x = range(n); w = 0.27
        ax.bar([i - w for i in x], sub.paper_robust_pct, w, color=C_PAPER, label="Paper")
        ax.bar(list(x), sub.whitebox_robust_pct, w, color=C_WB, label="Ours · white-box")
        tr = sub.transfer_robust_pct if "transfer_robust_pct" in sub else pd.Series([None] * n)
        ax.bar([i + w for i in x], tr, w, color=C_TR, label="Ours · transfer (Retrained, paper protocol)")
        lab = [r.scenario + " " + r.family + "\n" + ("" if r.method == "all" else r.method.split()[0] + " · ") + r.state for r in sub.itertuples()]
        ax.set_xticks(list(x)); ax.set_xticklabels(lab, fontsize=7, rotation=0); ax.set_ylim(25, 101); ax.set_ylabel("Conditional robust accuracy (%)")
        ax.set_title(f"{ttl} · {title}"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, fontsize=8, frameon=False); ax.grid(axis="y", alpha=0.25)
        fig.tight_layout(); fig.savefig(outdir / name, dpi=150); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4.6))
    for st, mk in [("Initial", "o"), ("Retrained", "s")]:
        s = df[df.state == st]; ax.scatter(s.paper_robust_pct, s.primary_robust_pct, marker=mk, s=40, label=f"{st} ({'white-box' if st == 'Initial' else 'transfer'})",
                                           c=[C_WB if st == "Initial" else C_TR] * len(s), edgecolors="white", linewidths=0.6)
    ax.plot([0, 100], [0, 100], color=C_PAPER, lw=1, ls="--"); ax.fill_between([0, 100], [-2, 98], [2, 102], color="#1a9e77", alpha=0.08, label="within ±2 pp")
    ax.set_xlim(50, 101); ax.set_ylim(50, 101); ax.set_xlabel("Paper robust accuracy (%)"); ax.set_ylabel("Our robust accuracy (%)")
    ax.set_title(f"Every cell against the paper · {title}"); ax.legend(fontsize=8, frameon=False, loc="lower right"); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(outdir / "agreement.png", dpi=150); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 3.6)); s = df.reset_index(drop=True)
    ax.bar([i - 0.2 for i in s.index], s.paper_clean_pct, 0.4, color=C_PAPER, label="Paper"); ax.bar([i + 0.2 for i in s.index], s.clean_pct, 0.4, color=C_WB, label="Ours")
    ax.set_xticks(list(s.index)); ax.set_xticklabels([f"{r.table}" for r in s.itertuples()], fontsize=7); ax.set_ylim(50, 100); ax.set_xlabel("Table of each cell")
    ax.set_ylabel("Clean accuracy (%)"); ax.set_title(f"Clean accuracy of the scored model in each cell · {title}"); ax.legend(frameon=False, fontsize=8); ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(); fig.savefig(outdir / "clean.png", dpi=150); plt.close(fig)

def curves(round_dir, outdir, title):
    import glob
    hs = sorted(glob.glob(str(round_dir / "results" / "cells" / "*" / "*" / "*" / "training" / "history.csv")))
    if not hs: return
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, s in zip(axes, ["UAV", "AP", "GCS"]):
        for h in hs:
            p = Path(h).parts
            if p[-5] != s: continue
            d = pd.read_csv(h); kind = p[-4].replace("difs-", "").replace("-fpc", "").upper().replace("FULL-INPUT", "all inputs")
            ax.plot(d.epoch, 100 * d.validation_accuracy, marker="o", ms=3, lw=1.2, label=f"{kind} · {p[-3].upper()}")
        ax.set_title(s); ax.set_xlabel("Epoch"); ax.grid(alpha=0.25)
    axes[0].set_ylabel("Clean validation accuracy (%)"); axes[-1].legend(fontsize=7, frameon=False, loc="lower right")
    fig.suptitle(f"Adversarial retraining curves · {title}"); fig.tight_layout(); fig.savefig(outdir / "retraining-curves.png", dpi=150); plt.close(fig)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("round_dir", type=Path); p.add_argument("--overrides", type=Path); p.add_argument("--title", default="")
    a = p.parse_args(); df = build(a.round_dir, a.overrides)
    df.to_csv(a.round_dir / "results" / "table-12-17.csv", index=False)
    (a.round_dir / "TABLES.md").write_text(markdown(df) + "\n")
    figures(df, a.round_dir / "figures", a.title); curves(a.round_dir, a.round_dir / "figures", a.title)
    m = df.primary_robust_pct.notna().sum(); print(f"{m}/36 cells with a primary score")
    print(df.groupby(["method", "state"]).delta_primary_pp.agg(["count", "min", "max", "mean"]).round(2))
