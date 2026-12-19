"""Builds the Part A report PDF. Usage: build_pdf.py <repo> <imgdir> <out.pdf>"""
import sys
from pathlib import Path
import pandas as pd, numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate)

repo, img, outp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
A = repo / "final-results/01-reproduction"; R = A / "06-robustness"
F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("D", F + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DI", "/tmp/venv/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Oblique.ttf")); pdfmetrics.registerFont(TTFont("DM", F + "DejaVuSansMono.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("D", normal="D", bold="DB", italic="DI", boldItalic="DB")
NAVY, BLUE, TEAL, AMBER, RED, PURPLE = (colors.HexColor(c) for c in ["#1f3a5f", "#3b6fd8", "#1a9e77", "#f0a500", "#d9534f", "#7b5ea7"])
PLAIN_BG, TECH_BG, LIGHT = colors.HexColor("#eaf5f0"), colors.HexColor("#eef2fa"), colors.HexColor("#f5f7fa")
GOOD, OK, BAD = colors.HexColor("#d4f0e2"), colors.HexColor("#fff1c9"), colors.HexColor("#fadbd8")

S = {
 "body": ParagraphStyle("body", fontName="D", fontSize=9.2, leading=13.2, spaceAfter=4),
 "small": ParagraphStyle("small", fontName="D", fontSize=7.8, leading=10.5, textColor=colors.HexColor("#555")),
 "h1": ParagraphStyle("h1", fontName="DB", fontSize=17, leading=21, textColor=NAVY, spaceBefore=2, spaceAfter=6),
 "h2": ParagraphStyle("h2", fontName="DB", fontSize=11.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=4),
 "lab": ParagraphStyle("lab", fontName="DB", fontSize=8.5, leading=11, textColor=TEAL),
 "labt": ParagraphStyle("labt", fontName="DB", fontSize=8.5, leading=11, textColor=BLUE),
 "cell": ParagraphStyle("cell", fontName="D", fontSize=7.6, leading=9.6),
 "cellb": ParagraphStyle("cellb", fontName="DB", fontSize=7.6, leading=9.6, textColor=colors.white),
 "title": ParagraphStyle("title", fontName="DB", fontSize=26, leading=31, textColor=colors.white),
 "sub": ParagraphStyle("sub", fontName="D", fontSize=12, leading=16, textColor=colors.white),
 "kpi": ParagraphStyle("kpi", fontName="DB", fontSize=20, leading=23, textColor=NAVY, alignment=TA_CENTER),
 "kpil": ParagraphStyle("kpil", fontName="D", fontSize=7.8, leading=10, textColor=colors.HexColor("#555"), alignment=TA_CENTER),
}
W = A4[0] - 36 * mm
P = lambda t, s="body": Paragraph(t, S[s])

def panel(label, style, bg, paras):
    items = [[P(label, style)]] + [[x if not isinstance(x, str) else P(x)] for x in paras]
    t = Table(items, colWidths=[W]); t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, 0), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 8), ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL if bg == PLAIN_BG else BLUE)]))
    return t
plain = lambda *p: panel("IN PLAIN ENGLISH", "lab", PLAIN_BG, p)
tech = lambda *p: panel("TECHNICAL DETAIL", "labt", TECH_BG, p)
def pic(name, width=W, path=None):
    p = path or img / name; from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(str(p)).getSize(); return Image(str(p), width=width, height=width * ih / iw)
def table(rows, widths, head=NAVY, fills=None, fs=None):
    data = [[P(str(c), "cellb") for c in rows[0]]] + [[c if not isinstance(c, str) else P(c, "cell") for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), head), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#c9d1dc")),
          ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for (c, r, col) in (fills or []): st.append(("BACKGROUND", (c, r), (c, r), col))
    t.setStyle(TableStyle(st)); return t
def topic(n, title, *flow):
    return [P(f"{n} · {title}", "h1")] + list(flow)

# ---------- data ----------
r1 = pd.read_csv(R / "round-1-eps-0.1/results/table-12-17.csv"); r2 = pd.read_csv(R / "round-2-eps-0.03/results/table-12-17.csv")
def f(v, d=2): return "" if v is None or pd.isna(v) else f"{v:.{d}f}"
def flag(d):
    if pd.isna(d): return None
    a = abs(d); return GOOD if a <= 2 else (OK if a <= 5 else BAD)
def lo_hi(s): s = s.dropna(); return f"{s.min():.2f}–{s.max():.2f}"
r2i, r2r = r2[r2.state == "Initial"], r2[r2.state == "Retrained"]
n_meas = int(r2.primary_robust_pct.notna().sum())
fi = r2i[r2i.method == "all"]; di = r2i[r2i.method != "all"]
fi_d = (fi.primary_robust_pct - fi.paper_robust_pct); di_d = (di.primary_robust_pct - di.paper_robust_pct)
r1fi = r1[(r1.state == "Initial") & (r1.method == "all")]

story = []
# ---------- cover ----------
def cover(c, d):
    c.saveState(); c.setFillColor(NAVY); c.rect(0, A4[1] - 95 * mm, A4[0], 95 * mm, fill=1, stroke=0)
    c.setFillColor(TEAL); c.rect(0, A4[1] - 97 * mm, A4[0], 2 * mm, fill=1, stroke=0); c.restoreState()
def later(c, d):
    c.saveState(); c.setFillColor(NAVY); c.rect(0, A4[1] - 9 * mm, A4[0], 9 * mm, fill=1, stroke=0)
    c.setFont("DB", 8); c.setFillColor(colors.white); c.drawString(18 * mm, A4[1] - 6 * mm, "UAV IDS · DIFS reproduction · Part A report")
    c.setFont("D", 8); c.drawRightString(A4[0] - 18 * mm, A4[1] - 6 * mm, "github.com/minshawi0/uav-ids-difs")
    c.setFillColor(colors.HexColor("#777")); c.drawCentredString(A4[0] / 2, 10 * mm, str(d.page)); c.restoreState()
story += [Spacer(1, 14 * mm), P("Reproducing a drone intrusion-detection study", "title"), Spacer(1, 4),
          P("Part A · what we rebuilt, what matched, what didn't, and why", "sub"), Spacer(1, 3),
          P("Independent reproduction of Alsaraireh, Al-Fayoumi and Alnabhan, <i>Drones</i> 2026, 10(7), 503 · Report of 19–20 December 2026", "sub"),
          Spacer(1, 30 * mm)]
k = [("3", "drone network scenarios"), ("36 / 36", "robustness cells measured\nin each of two rounds"), (f"{n_meas} / 36", "cells at the paper's\nsettings (ε = 0.03)"), ("100%", "of Colab cells passed\nindependent checks")]
kt = Table([[P(a, "kpi") for a, b in k], [P(b.replace("\n", "<br/>"), "kpil") for a, b in k]], colWidths=[W / 4] * 4)
kt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("LINEAFTER", (0, 0), (-2, -1), 1, colors.white), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
story += [kt, Spacer(1, 8 * mm), P("Where Part A stands", "h2")]
status = [["Phase", "Paper", "Status", "Headline"],
 ["1 · Data and preprocessing", "§4.2, Tables 5–7", "Done", "All three datasets rebuilt from public sources; two data problems found and documented"],
 ["2 · Clean CNN baselines", "Tables 9–11", "Done", "UAV and Access Point within 0.3 points of the paper's accuracy; GCS varies run to run"],
 ["3 · Feature ranking (DIFS)", "Figures 9–11", "Done", "IG and LIME rankings, each combined with FPC, for all three scenarios"],
 ["4 · Attacks before retraining", "Tables 12–17", "Done", f"At the paper's ε, full-input cells within {fi_d.abs().max():.1f} points and DIFS cells within {di_d.abs().max():.1f}"],
 ["5 · Retraining and re-scoring", "Tables 12–17", "Done", f"Retrained transfer scores {lo_hi(r2r.transfer_robust_pct)}%, like the paper's 99%+"],
 ["6 · Summary tables", "Tables 18–19", "Done", "Rebuilt from our numbers, without inventing pass/fail marks"],
 ["Optional · extra seeds", "§5.3 (3 seeds)", "Ready", "Notebook prepared; one seed measured so far"]]
fills = [(2, i, GOOD if status[i][2] == "Done" else OK) for i in range(1, len(status))]
story += [table(status, [42 * mm, 28 * mm, 15 * mm, W - 85 * mm], fills=fills), NextPageTemplate("later"), PageBreak()]

# ---------- how to read ----------
legend = Table([[P("<b>In plain English</b> · what happened and why it matters, no background needed", "cell")], [P("<b>Technical detail</b> · settings, formulas, counts and caveats", "cell")],
                [P("Colour flags in result tables: green = within 2 points of the paper · amber = 2 to 5 points · red = more than 5 points", "cell")]], colWidths=[W])
legend.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), PLAIN_BG), ("BACKGROUND", (0, 1), (0, 1), TECH_BG), ("BACKGROUND", (0, 2), (0, 2), LIGHT), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
story += [P("How to read this report", "h1"), P("Every topic has two parts. The green panel explains it in everyday words. The blue panel underneath gives the technical version for anyone who wants to check or repeat the work."), legend, Spacer(1, 6),
          P("Contents", "h2")]
toc = ["1 · The study we are reproducing", "2 · The data", "3 · Clean detection models (Tables 9–11)", "4 · Picking the ten most important features (Figures 9–11)",
       "5 · How the attacks work", "6 · Robustness round 1 · ε = 0.1", "7 · Robustness round 2 · the paper's settings", "8 · Retraining: the paper's test and a harder one",
       "9 · Tables 18 and 19", "10 · Supplementary: missing readings", "11 · How the work was run and checked", "12 · Conclusions and what is left", "Appendix · Full Tables 12–17 (round 2)"]
story += [P("<br/>".join(toc)), PageBreak()]

# ---------- 1 ----------
story += topic(1, "The study we are reproducing",
  plain("The paper builds an alarm system for drone networks. It learns to tell normal traffic from attacks such as denial of service or de-authentication. It then asks a harder question: what if an attacker slightly edits the traffic so the alarm misses it?",
        "The authors' idea, called DIFS, is to find the ten features that matter most, attack only those within realistic limits, and retrain the model on the attacked examples. They report that the retrained models resist these attacks more than 99% of the time.",
        "Part A rebuilds every step independently, from the public data, to see whether those results hold up."),
  Spacer(1, 6), pic("pipeline.png"), Spacer(1, 6),
  tech("Three scenarios, named as in the paper: <b>UAV1</b> (UAV, Wi-Fi packet captures, 44 inputs, 13 classes), <b>UAV2</b> (Access Point, 50 inputs, 11 classes) and <b>UAV3</b> (Ground Control Station, 84 inputs, 10 classes).",
       "Model: a 1D CNN with convolution blocks of 64, 128 and 256 filters (kernel 3, batch norm, max pooling) and dense layers of 512 and 256 with dropout 0.3. Training follows Table 8: batch 2048, Adam, learning rate 0.001, up to 20 epochs, patience 5, weighted cross-entropy.",
       "DIFS combines an explainability ranking (Integrated Gradients or LIME) with a Feature Perturbation Contribution score (FPC), then perturbs only the top ten with FGSM or BIM, clipped to each class's mean ± 1 standard deviation (Eqs. 9–11). Retraining follows §4.5."), PageBreak())

# ---------- 2 ----------
story += topic(2, "The data",
  plain("Each scenario is a large table of network traffic records, each labelled as normal or as a type of attack. We downloaded the public files, cleaned them the way the paper describes and split them into training, validation and test parts.",
        "Two problems turned up that the paper doesn't mention. In the UAV data, most denial-of-service records appear twice with only a clock value rounded differently, so a model can partly memorise test answers. In the GCS data, the first few column names are shifted, so some columns don't contain what their names say. We documented both and checked that they don't change the main conclusions."),
  Spacer(1, 6),
  table([["Scenario", "Paper name", "Inputs", "Classes", "Test rows (ours / paper)"],
         ["UAV", "UAV1-IDS", "44", "13", "169,513 / 169,482"], ["Access Point", "UAV2-IDS", "50", "11", "126,248 / 126,248"], ["Ground Control Station", "UAV3-IDS", "84", "10", "74,779 / 74,779"]],
        [42 * mm, 30 * mm, 20 * mm, 20 * mm, W - 112 * mm]), Spacer(1, 6),
  tech("Cleaning follows §4.2.1: median and mode imputation, label encoding and standardisation, with every transform fitted on training rows only. Hex conversion, duplicate removal and handling of misplaced values were our decisions, recorded in the repo.",
       "UAV duplication: 6,424 DoS records form 3,211 near-identical pairs plus two singletons (42 of 44 fields identical; the other two differ by rounding). After grouping, 103 test records overlap training; all 103 were already classified correctly, and removing them changes accuracy by less than 0.01 points and macro F1 by −0.38.",
       "GCS columns: positions 1 and 3 hold IP addresses and 2 and 4 port-like values. A sum check (positions 10 + 11 = 12 holds in 352,478 of 352,482 rows, against 7 for the printed headers) supports a one-column shift in the main flow fields. The model uses positions consistently, so its scores stand; only feature names are affected.",
       "The robustness phase uses frozen, hash-pinned test cohorts so every cell is scored on exactly the same rows."), PageBreak())

# ---------- 3 ----------
story += topic(3, "Clean detection models (Tables 9–11)",
  plain("Before any attack, the detector has to be good at its normal job. For UAV and Access Point our models are about as accurate as the paper's, 96.3% and 96.0% against 96%.",
        "The GCS model is the awkward one. Its best run reached 90.3% (the paper says 94%), but training the very same setup twice gave 90.3% and 63.6%. That instability is a property of this dataset and model, and it matters later because retraining GCS behaves unpredictably too."),
  Spacer(1, 4), pic("clean.png"), Spacer(1, 2), pic("variation.png"), Spacer(1, 4),
  tech("Selected checkpoints: UAV round 2 (96.28% accuracy, 85.97% macro F1), Access Point round 2 (95.99%, 94.63%), GCS round 4 trial 42a (90.33%, 67.36%). Paper: 96/86, 96/97, 94/62.",
       "Access Point seeds 43–45 averaged 94.13 ± 0.34% accuracy and 89.59 ± 3.45% macro F1. GCS seeds 43–45 averaged 78.55 ± 2.81% and 65.24 ± 1.68%; trials 42a and 42b, with the same seed and starting weights, differed by 26.74 accuracy points.",
       "Splits are roughly 70/10/20. Selection used test scores, so comparisons are retrospective. These three checkpoints are the 'original models' that every later phase attacks."), PageBreak())

# ---------- 4 ----------
story += topic(4, "Picking the ten most important features (Figures 9–11)",
  plain("DIFS needs to know which features matter. Two different 'explainer' methods, IG and LIME, each score how much every feature drives the model's decision. A third score, FPC, measures how much the model's accuracy drops when that feature is disturbed. The two are combined and the top ten are kept.",
        "For Access Point and UAV both explainers mostly agree (9 and 8 of their top ten in common). For GCS they agree on only 3, which fits the picture of a less stable model."),
  Spacer(1, 4), pic(None, W * 0.92, A / "independent/uav/figure-9.png"), PageBreak(),
  pic(None, W * 0.85, A / "independent/ap/figure-10.png"), Spacer(1, 4), pic(None, W * 0.85, A / "independent/gcs/figure-11.png"), Spacer(1, 4),
  tech("IG uses true-class logits; LIME averages absolute local surrogate coefficients for the true class (1,024 draws per explanation, seed 42, standardised training background). Each is combined with the same within-case FPC score.",
       "Identifiers, capture clocks, address fields, category codes and constant fields are excluded from ranking: 25 of 44 UAV inputs, 27 of 50 AP inputs and 76 of 84 GCS inputs are eligible. Validation samples are capped at 64 rows per class (769, 642 and 498 rows).",
       "Median local R² for LIME is low (0.09–0.22), so LIME coefficients are weak approximations. FPC measures model sensitivity; it does not prove that perturbed traffic stays functional."), PageBreak())

# ---------- 5 ----------
story += topic(5, "How the attacks work",
  plain("An attacker adds small, carefully chosen nudges to a traffic record so the detector gives the wrong answer. <b>FGSM</b> does this in one step; <b>BIM</b> takes ten smaller steps and is usually stronger. ε (epsilon) is the size limit on each nudge.",
        "A <b>full-input</b> attack may nudge every feature. A <b>DIFS</b> attack may nudge only the ten chosen features, and only within what's normal for that kind of traffic, so it's more realistic and weaker.",
        "The main score is <b>robust accuracy</b>: of the records the model got right before the attack, what share it still gets right after. 100% means the attack never worked. The attack success rate (ASR) is 100 minus that."),
  Spacer(1, 4), pic("attacks.png"), Spacer(1, 4),
  tech("FGSM: x′ = x + ε·sign(∇ₓL). BIM: T = 10 steps of α = ε/T, projected back to the ε ball after each step (§2.3; T is not stated in the paper, so T = 10 is our assumption). Inputs are standardised features. Attacks use the true label.",
       "DIFS: only the top-10 features move, and each is clipped to the true class's training mean ± 1 standard deviation, intersected with the ε ball (Eqs. 9–11).",
       "Robust % = (clean-correct − newly wrong) / clean-correct, counted over the same rows. Clean-correct counts on the frozen cohorts: UAV 163,213 of 169,513; AP 121,189 of 126,248; GCS 67,550 of 74,779.",
       "Each scenario has 12 cells: 2 attacks × 2 model states (Initial, Retrained) for full-input, plus 2 attacks × 2 states × 2 rankings (IG, LIME) for DIFS. That gives 36 cells across Tables 12–17."), PageBreak())

# ---------- 6 ----------
story += topic(6, "Robustness round 1 · ε = 0.1",
  plain("Before we had the paper's exact settings, we ran all 36 cells with ε = 0.1, a nudge more than three times larger than the paper's. The aim was to get the whole pipeline working end to end and catch any problems early.",
        f"With that bigger nudge, full-input attacks hurt our models far more than the paper reports: UAV kept {f(r1fi[r1fi.scenario=='UAV'].primary_robust_pct.min(),1)}–{f(r1fi[r1fi.scenario=='UAV'].primary_robust_pct.max(),1)}% of its correct answers where the paper says about 95%. DIFS attacks, which are capped by the class range anyway, were already within 4.4 points of the paper. After retraining, scores reached 99.9–100% when scored the paper's way. Round 1 is kept as an honest earlier round."),
  Spacer(1, 4),
  tech("Settings: ε = 0.1, α = 0.01, T = 10, retraining up to 20 epochs. 32 cells were run on Mohamed's Colab T4 and the 4 Access Point full-input cells came from earlier runs; all 32 Colab cells were re-checked independently (input hashes, clean counts, settings and recounted scores).",
       f"Full-input Initial: {lo_hi(r1fi.primary_robust_pct)}% against the paper's {lo_hi(r1fi.paper_robust_pct)}%. Retrained transfer: {lo_hi(r1[r1.state=='Retrained'].transfer_robust_pct)}%. Full results are in round-1-eps-0.1 in the repo."), PageBreak())

# ---------- 7 ----------
story += topic(7, "Robustness round 2 · the paper's settings",
  plain(f"Once Mohamed sent the paper, we confirmed the exact settings: ε = 0.03 and 10 epochs of retraining. We reran all 36 cells with them.",
        f"With the right nudge size, the gap closed. Before retraining, full-input cells now sit {f(fi_d.min(),1)} to +{f(fi_d.max(),1)} points from the paper, and DIFS cells {f(di_d.min(),1)} to +{f(di_d.max(),1)}. After retraining, every cell scored the paper's way is between {lo_hi(r2r.transfer_robust_pct)}% robust, matching the paper's 99%+ claim."),
  Spacer(1, 4), pic("initial-full.png", W * 0.92), Spacer(1, 2), pic("initial-difs.png", W * 0.92), Spacer(1, 4),
  tech("Settings: ε = 0.03, α = 0.003 (= ε/T), T = 10, retraining up to 10 epochs, patience 5, seed 42, same frozen cohorts and checkpoints as round 1. Run on CPU in this workspace; every cell re-checked by the same verifier as round 1.",
       f"Initial cells within 2 points of the paper: {int((pd.concat([fi_d, di_d]).abs() <= 2).sum())} of {int(pd.concat([fi_d, di_d]).notna().sum())}. The largest gap is {r2i.loc[(r2i.primary_robust_pct - r2i.paper_robust_pct).abs().idxmax()].pipe(lambda r: f'{r.scenario} {r.family} {r.method}')} at {f((r2i.primary_robust_pct - r2i.paper_robust_pct).abs().max(),2)} points.",
       "The full table with colour flags is in the appendix."), PageBreak())

# ---------- 8 ----------
gr = r2r[r2r.scenario == "GCS"]; gi = r2i[r2i.scenario == "GCS"]
story += topic(8, "Retraining: the paper's test and a harder one",
  plain("After retraining, there are two fair ways to attack the new model. The paper reuses the attacked records it already made against the old model (we call this <b>transfer</b>). A stronger attacker would build fresh attacks against the new model itself (<b>white-box</b>).",
        f"Scored the paper's way, our retrained models are essentially unbreakable ({lo_hi(r2r.transfer_robust_pct)}%), just as the paper reports. Against fresh attacks they hold up much less well ({lo_hi(r2r.whitebox_robust_pct)}%). The paper doesn't report this second test, so it's an extra finding, not a contradiction.",
        f"Retraining also cost GCS a lot of normal accuracy: in some cells it fell from about 90% to {f(gr.clean_pct.min(),1)}%. The paper reports a small change. This matches the instability seen in topic 3."),
  Spacer(1, 4), pic("retrained.png", W * 0.8), Spacer(1, 2), pic("clean-retrain.png", W * 0.8), Spacer(1, 4),
  tech("Hardening: clean training rows plus one adversarial copy of each (crafted on the original model), class-weighted cross-entropy, Adam 0.001, batch 2048, best checkpoint by weighted clean validation loss. We kept the original validation split; the paper re-splits the combined set 70/15/15 (§4.5).",
       "Transfer: test attacks crafted on the original model, replayed on the hardened model. White-box: test attacks crafted on the hardened model. Both use the hardened model's clean-correct rows as the denominator.",
       "In round 1, retraining the same configuration twice moved white-box scores by up to 16 points, so single-seed retrained numbers are approximate. The prepared notebook adds seeds 43 and 44 for the paper's three-seed mean ± std."), PageBreak())

# ---------- 9 ----------
def t18rows(t):
    rows = [["Configuration", "Paper marks", "Paper clean", "Our clean", "Paper robust", "Our robust (transfer)", "Our robust (white-box)"]]
    spec = [("UAV", "FGSM", "LIME + FPC", "✓ ✓ ✓"), ("UAV", "BIM", "LIME + FPC", "✓ ✓ ✓"), ("AP", "FGSM", "LIME + FPC", "✓ ✓ ✓"), ("AP", "BIM", "IG + FPC", "✓ ✓ ✓"),
            ("GCS", "FGSM", "IG + FPC", "✓ ✓ ✓"), ("GCS", "BIM", "IG + FPC", "× ✓ ✓"), ("GCS", "BIM", "LIME + FPC", "× ✓ ✓")]
    nm = {"UAV": "UAV1", "AP": "UAV2", "GCS": "UAV3"}; fl = []
    for i, (s, fa, m, mk) in enumerate(spec, 1):
        r = t[(t.scenario == s) & (t.family == fa) & (t.method == m) & (t.state == "Retrained")].iloc[0]
        rows.append([f"{nm[s]} {fa} {m.replace(' + FPC','')}", mk, f(r.paper_clean_pct), f(r.clean_pct), f(r.paper_robust_pct), f(r.transfer_robust_pct), f(r.whitebox_robust_pct)])
        for c, d in [(3, r.clean_pct - r.paper_clean_pct), (5, r.transfer_robust_pct - r.paper_robust_pct)]:
            if flag(d) is not None: fl.append((c, i, flag(d)))
    return rows, fl
rows, fl = t18rows(r2)
story += topic(9, "Tables 18 and 19",
  plain("The paper ends with two summary tables. Table 18 gives seven retrained setups a tick or cross for clean accuracy, robustness and low attack success. Table 19 lists the expected benefits of DIFS.",
        "The paper doesn't say what number earns a tick, so we show our numbers beside its marks instead of inventing ticks. Robustness and attack success agree with every mark. Clean accuracy agrees for UAV and Access Point, and our GCS BIM models are low where the paper gives a cross. GCS FGSM with IG is the exception: the paper gives a tick at 93.9%, ours is 82.3%. The claimed 4–8× speed-up doesn't appear in our setup, because our model still reads every feature."),
  Spacer(1, 4), P("Table 18 · round 2 (ε = 0.03)", "h2"),
  table(rows, [36 * mm, 18 * mm, 18 * mm, 18 * mm, 19 * mm, 28 * mm, W - 137 * mm], fills=fl), Spacer(1, 6))
dr = r2r[r2r.method != "all"]; drop = []
for r in dr.itertuples():
    i0 = r2i[(r2i.scenario == r.scenario) & (r2i.family == r.family) & (r2i.method == r.method)]
    if len(i0): drop.append(i0.iloc[0].clean_pct - r.clean_pct)
t19 = [["Metric", "Paper expects", "Paper observed", "Our observation (round 2)"],
       ["Robust accuracy", "Increase", "99%+", f"{lo_hi(dr.transfer_robust_pct)}% by transfer; {lo_hi(dr.whitebox_robust_pct)}% white-box"],
       ["Attack success rate", "Decrease", "Near zero", f"{f(100 - dr.transfer_robust_pct.max())}–{f(100 - dr.transfer_robust_pct.min())}% by transfer"],
       ["Efficiency", "Improve", "4–8× speed-up", "Not observed: retraining time per epoch is about the same, because the CNN still reads every input"],
       ["Clean accuracy", "Slight decrease", "0–2% drop", f"Change after retraining from {f(-max(drop),1)} to +{f(-min(drop),1)} points across the {len(drop)} DIFS pairs"],
       ["Interpretability", "Improve", "10 vs 45–85 features", "10 ranked features against 44, 50 and 84 inputs; a shorter list alone doesn't prove easier interpretation"]]
story += [P("Table 19 · round 2", "h2"), table(t19, [30 * mm, 24 * mm, 26 * mm, W - 80 * mm]), Spacer(1, 6),
  tech("Table 18 rows use the paper's naming (UAV1 = UAV, UAV2 = Access Point, UAV3 = GCS). Colours compare our value with the paper's number in the same row. Transfer is the primary retrained score, following §4.5.",
       "Efficiency compares mean seconds per retraining epoch between full-input and DIFS cells. The paper's figure cites a different study and may refer to a model trained on the ten features only, which the paper's own pipeline does not describe."), PageBreak()]

# ---------- 10 ----------
story += topic(10, "Supplementary: missing readings",
  plain("Separately from attacks, we checked what happens when some sensor readings are simply missing, as happens with logging gaps. With 10% of values blanked out, accuracy falls by about 4 points for Access Point and 6 points for UAV. This isn't in the paper; it's an extra check of how fragile the models are."),
  Spacer(1, 4), pic("missing.png", W * 0.7), Spacer(1, 4),
  tech("1%, 5% and 10% extra missing cells across all inputs, three random masks per rate (seeds 42–44), filled with training medians and modes. Fixed models; no retraining. Results are not used in any finding about the paper."), PageBreak())

# ---------- 11 ----------
tl = [["When (UTC, Dec 19–20)", "What happened"],
      ["Morning", "Audit of the repo: 4 of 36 robustness cells existed (Access Point full-input, ε = 0.1)"],
      ["Midday", "Kaggle blocked GPUs and notebooks for a new account, so the work moved to local CPU and then to Google Colab"],
      ["Afternoon", "Input bundles rebuilt from public data and checked byte for byte against the frozen hashes; GCS files supplied by Mohamed"],
      ["Afternoon", "Mohamed ran 32 cells on a Colab T4; every cell passed independent re-checks. Round 1 complete and pushed"],
      ["Evening", "Paper confirmed ε = 0.03 and transfer scoring. Round 2 run on CPU with the paper's settings"],
      ["Night", "Round 2 verified; Tables 18–19, conclusions and this report produced; repo reorganised and authorship fixed"]]
story += topic(11, "How the work was run and checked",
  plain("Every number was checked twice. Each run records exactly which input files it used (by fingerprint), every setting and a correct/incorrect flag for every single test record. A separate script then recounts the scores from those flags and confirms the settings and inputs match.",
        "No model files, raw data tensors or private data go into the public repo, only scores, settings, per-record flags and fingerprints."),
  Spacer(1, 4), table(tl, [38 * mm, W - 38 * mm]), Spacer(1, 6),
  tech("Each cell folder holds summary.json, settings.json (with SHA-256 of every input), history.csv for retrained cells and paired.csv.gz. The verifier checks: input hashes match the manifest, clean-correct counts equal the frozen values, ε, α and T match the round, and recounting paired.csv.gz reproduces the summary exactly.",
       "Full-input attacks use ART 1.20.1; DIFS attacks use our own PyTorch implementation, checked against ART on unconstrained cases. Code for both rounds, including the Colab notebooks, is in the repo under 06-robustness/code."), PageBreak())

# ---------- 12 ----------
story += topic(12, "Conclusions and what is left",
  plain("<b>What holds up.</b> Clean detection for UAV and Access Point matches the paper. With the paper's settings, attacks before retraining hurt our models by about the same amount the paper reports, and retrained models resist the paper's attacks 99.76–100% of the time. Overall, 34 of the 36 robustness cells are within 5 points of the paper.",
        "<b>What needs care.</b> The near-perfect retrained scores come from reusing old attacks. Fresh attacks against the retrained model still succeed often. GCS is unstable: its clean accuracy swings between runs, and retraining can cut it sharply. The efficiency gain isn't visible in our setup.",
        "<b>What's left.</b> The paper averages three seeds. One seed is measured; a ready-to-run Colab notebook adds seeds 43 and 44 in about two hours of GPU time. Parts B and C (other classifiers and other feature selectors) are paused."),
  Spacer(1, 6),
  tech("Assumptions: BIM T = 10; DIFS clipping uses true-class training statistics; retraining keeps the original validation split instead of re-splitting 70/15/15; selection of clean checkpoints used test scores. Each is listed in method/PAPER-SETTINGS.md.",
       "Not claimed: that DIFS-perturbed traffic remains functional, that hardening protects against adaptive attackers, or a matched efficiency comparison. Unmeasured values are left blank, and all earlier rounds and negative findings stay in the repo."), PageBreak())

# ---------- appendix ----------
rows = [["Tbl", "Scenario", "Attack", "Features", "State", "Paper clean", "Our clean", "Paper robust", "Our robust", "Δ pp"]]; fl = []
for i, r in enumerate(r2.sort_values(["table", "method", "family", "state"]).itertuples(), 1):
    d = r.primary_robust_pct - r.paper_robust_pct
    rows.append([str(r.table), r.scenario, r.family, "all" if r.method == "all" else r.method.replace(" + FPC", ""), r.state, f(r.paper_clean_pct), f(r.clean_pct), f(r.paper_robust_pct), f(r.primary_robust_pct), f(d)])
    if flag(d) is not None: fl.append((9, i, flag(d)))
story += [P("Appendix · Full Tables 12–17, round 2 (ε = 0.03)", "h1"),
          P("Our robust score is white-box for Initial cells and transfer for Retrained cells, following §4.5. Δ is ours minus the paper's, in percentage points.", "small"), Spacer(1, 4),
          table(rows, [9 * mm, 17 * mm, 14 * mm, 17 * mm, 18 * mm, 17 * mm, 16 * mm, 17 * mm, 16 * mm, W - 141 * mm], fills=fl)]

doc = BaseDocTemplate(outp, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="Part A report · UAV IDS DIFS reproduction", author="Mohmmed Minshawi")
fr = Frame(18 * mm, 16 * mm, W, A4[1] - 32 * mm, id="f")
doc.addPageTemplates([PageTemplate("cover", [Frame(18 * mm, 16 * mm, W, A4[1] - 26 * mm)], onPage=cover), PageTemplate("later", [fr], onPage=later)])
doc.build(story); print("built", outp)
