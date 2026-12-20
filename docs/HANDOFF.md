# Project handoff · start here

**Repository:** [minshawi0/uav-ids-difs](https://github.com/minshawi0/uav-ids-difs) · **Paper:** Alsaraireh, Al-Fayoumi & Alnabhan, *Drones* 2026, 10(7), 503 ([doi:10.3390/drones10070503](https://doi.org/10.3390/drones10070503)) · **Updated:** 20 December 2026 · Earlier handoffs: [archive](archive/README.md)

> [!IMPORTANT]
> **Using an AI assistant (Claude, ChatGPT or another)?** Give it this file and the repository link, and say: *"Read docs/HANDOFF.md in github.com/minshawi0/uav-ids-difs and follow the instructions for the assistant."* It will ask who you are and take it from there.

---

## 🤖 Instructions for the assistant

You are helping a member of a student research team continue this project. Read this whole file before you reply, then follow these steps.

**Step 1 · Ask who they are.** Your first message is a short welcome and this one question, with the names as a numbered list so they can answer with a number or a name:

> Hi! I've read the handoff for the UAV intrusion-detection project. Who are you?
>
> 1. Omar
> 2. Yusuf
> 3. Ismail
> 4. Farah
> 5. Maryam
>
> If you're someone else, just tell me your name.

Ask nothing else in that first message.

**Step 2 · Greet them and set them up.** Look up their name in the table below. Then, in one message:

1. Greet them by name.
2. Say which part they're on, what it's about in one sentence, and who their teammates are.
3. Sum up the project and Part A's results in three or four short lines (use [The project in one minute](#-the-project-in-one-minute) and [What Part A found](#-what-part-a-found)).
4. Give their part's objective and the first three steps of its plan.
5. Ask whether they already have the shared starting kit (`pay3.tgz`). If not, they can ask Mohamed for it.

| Name | Part | Teammates | Their section |
|---|---|---|---|
| Omar | **Part B · Supervised learning** | Yusuf, Ismail | [Part B](#-part-b--supervised-learning) |
| Yusuf | **Part B · Supervised learning** | Omar, Ismail | [Part B](#-part-b--supervised-learning) |
| Ismail | **Part B · Supervised learning** | Omar, Yusuf | [Part B](#-part-b--supervised-learning) |
| Farah | **Part C · Feature selection** | Maryam | [Part C](#-part-c--feature-selection) |
| Maryam | **Part C · Feature selection** | Farah | [Part C](#-part-c--feature-selection) |
| Anyone else | Ask which part they're helping with, or point them to Mohamed, who led Part A | | |

**Step 3 · Work through their part's plan with them,** one step at a time. Explain choices in plain words, give runnable code, and check results against the Part A baseline before calling anything an improvement.

**Rules for you, the assistant**

- Don't change anything under `final-results/01-reproduction/` (Part A). It is finished and verified. Read it and reuse its code, but write new work in the part's own folder.
- Use the **same data splits, metrics and settings** as Part A, so results are comparable. Pick models and settings on the **validation** set only, and look at the **test** set once, at the end.
- Report every run, including ones that did worse. Never round a result to make it look like a win.
- Keep private files private: don't commit `pay3.tgz`, data arrays (`.npz`, or `.npy` files of features) or new model checkpoints. Commit code, settings, scores, plots and short write-ups.
- Don't add yourself (or any AI) as an author or co-author on commits.
- If this file and the repository disagree, say so and ask the person rather than guessing.

---

## 🧭 The project in one minute

The paper builds an **intrusion detection system (IDS) for drone networks**: a 1-D convolutional neural network (CNN) that reads network traffic records and labels each one as normal or as a type of attack (DoS, de-authentication, MITM, fake landing and others). It then asks what happens when an attacker slightly edits the traffic to fool the detector (**adversarial attacks**: FGSM and BIM). Its answer is **DIFS**: pick the ten most important features, attack only those within realistic limits, and retrain the model on the attacked examples.

There are three datasets ("scenarios"), all from the public UAV-NIDD data:

| Scenario | Paper name | Inputs | Classes | Test rows |
|---|---|---:|---:|---:|
| UAV | UAV1-IDS | 44 | 13 | 169,513 |
| Access Point (AP) | UAV2-IDS | 50 | 11 | 126,248 |
| Ground Control Station (GCS) | UAV3-IDS | 84 | 10 | 74,779 |

The project has three parts:

| Part | Question | Who | Status |
|---|---|---|---|
| **A · Reproduce the paper** | Do the paper's results hold up when rebuilt independently? | Mohamed | ✅ Done (one seed) |
| **B · Supervised learning** | Is there a better classifier than the paper's CNN? | Omar, Yusuf, Ismail | 🟦 Starting |
| **C · Feature selection** | Is there a better way to pick the important features than DIFS? | Farah, Maryam | 🟦 Starting |

## ✅ What Part A found

Everything here is in the repo, checked, and explained in the [📄 Part A report (PDF)](../final-results/01-reproduction/Part-A-Report.pdf) and the one-page [conclusions](../final-results/01-reproduction/CONCLUSIONS.md).

- **Clean detection (Tables 9–11):** our CNN matches the paper for UAV (96.28% accuracy) and AP (95.99%). GCS is unstable: its best run reached 90.33%, but two runs with the same seed differed by 26.7 points.
- **Feature ranking (Figures 9–11):** two DIFS rankings per scenario, IG + FPC and LIME + FPC. They share 9 (AP), 8 (UAV) and 3 (GCS) of their top ten.
- **Attacks before retraining (Tables 12–17):** at the paper's settings (ε = 0.03), 17 of 18 cells are within 5 points of the paper.
- **After retraining:** 99.76–100% robust when scored the paper's way (attacks made against the original model), like the paper's 99%+. When the attack is built against the retrained model itself, it's 43.79–97.94%, so the protection is weaker than the paper suggests.
- **Tables 18–19:** robustness agrees with the paper; the claimed 4–8× speed-up isn't observed; GCS loses a lot of clean accuracy after retraining (down to 56.44%).
- **Optional follow-up:** the paper averages three seeds and Part A has one. Steps for seeds 43 and 44 are in the [Part A handoff](archive/HANDOFF-2026-12-20-part-a.md).

### The baseline your work is compared with

These numbers are the bar to beat. They come from the same test rows you'll use.

| Scenario | Accuracy | Macro F1 | Robust %, all inputs, FGSM / BIM | Robust %, DIFS IG, FGSM / BIM | Robust %, DIFS LIME, FGSM / BIM |
|---|---:|---:|---:|---:|---:|
| UAV | 96.28 | 85.97 | 94.75 / 94.69 | 99.88 / 99.88 | 99.89 / 99.89 |
| AP | 95.99 | 94.63 | 94.54 / 94.32 | 99.41 / 99.41 | 99.14 / 99.13 |
| GCS | 90.33 (3-seed mean 78.55) | 67.36 (mean 65.24) | 91.95 / 91.36 | 98.67 / 98.65 | 99.40 / 99.39 |

All attacks at ε = 0.03 on the original CNN. Robust % = of the test rows the model classified correctly before the attack, the share still correct after it. Full detail: [round 2 results](../final-results/01-reproduction/06-robustness/round-2-eps-0.03/README.md) · [clean CNN reports](../final-results/01-reproduction/README.md).

## 🧰 Shared starting kit (both parts)

| What | Where | Notes |
|---|---|---|
| **Ready-to-use data, models and feature lists** | `pay3.tgz` (40 MB, private, **ask Mohamed**) | SHA-256 `22f6cfca12421bfdeeeadf8a36f94fb52dffee4daca88931f0a96f14abaf625b` |
| Code that rebuilds the data from the public source | [UAV notebook](../final-results/01-reproduction/02-uav/round-2/UAV-Round-2.ipynb) · [AP notebook](../final-results/01-reproduction/01-access-point/round-2/AP-Round-2.ipynb) · [GCS notebook](../part1/GCS-Round-4.ipynb) · [download script](../scripts/download_data.sh) | Only needed without `pay3.tgz`. The `train_rows.npy`, `val_rows.npy` and `test_rows.npy` beside each notebook fix the split. |
| Attack and retraining code | [`06-robustness/code/round-2/`](../final-results/01-reproduction/06-robustness/code/round-2/) | `full-input-runner.py`, `difs-robustness-runner.py`, `transfer-scores.py`, `run-cells.py` |
| Result checker | [`verify_cells.py`](../final-results/01-reproduction/06-robustness/code/verify_cells.py) | Recounts scores from per-row flags |
| How each robustness number is measured | [protocol](../final-results/01-reproduction/06-robustness/method/PROTOCOL.md) · [paper settings](../final-results/01-reproduction/06-robustness/method/PAPER-SETTINGS.md) | |
| The CNN explained simply | [CNN-EXPLAINED.md](CNN-EXPLAINED.md) | |

**Inside `pay3.tgz`:**

```text
kaggle-packages/<UAV|AP|GCS>/
  training-cohorts.npz   train_x, train_y, val_x, val_y   (standardized, ready to train on)
  test-cohort.npz        x, y, sample_id                  (the frozen test rows)
  original-best.pt       Part A's CNN checkpoint
  model_defs.py          the CNN architecture
  manifest.json          row counts, class count and SHA-256 of every file
difs-inputs/<UAV|AP|GCS>/
  feature_names.json     the input columns, in model order
  top10.csv              DIFS IG + FPC top ten   (columns include rank, feature)
  lime-top10.csv         DIFS LIME + FPC top ten
scripts/                 the round 2 runners
```

Load it like this:

```python
import numpy as np, json
S = "UAV"   # or "AP", "GCS"
tr = np.load(f"kaggle-packages/{S}/training-cohorts.npz")
te = np.load(f"kaggle-packages/{S}/test-cohort.npz")
Xtr, ytr, Xva, yva = tr["train_x"], tr["train_y"], tr["val_x"], tr["val_y"]
Xte, yte = te["x"], te["y"]
names = json.load(open(f"difs-inputs/{S}/feature_names.json"))
```

**Environment:** Python 3.12 with `pip install -r requirements.txt` (PyTorch, scikit-learn, pandas, LIME, Captum). For attacks, add `pip install adversarial-robustness-toolbox==1.20.1`. A free Colab T4 GPU is enough. All 36 robustness cells took about 8 hours on CPU and about 1 hour on a T4.

---

## 🟦 Part B · Supervised learning

**Team:** Omar, Yusuf, Ismail · **Folder:** [`final-results/02-supervised-learning/`](../final-results/02-supervised-learning/README.md) (one subfolder per scenario)

### Objective

Find a supervised learning model or method that does better than the paper's 1-D CNN on the same data: higher macro F1 and accuracy, more stable results across runs (especially for GCS), and robustness at least as good under the same attacks.

### Candidates to consider

Pick two or three, with a reason for each. Good starting points:

- **Gradient-boosted trees** (XGBoost, LightGBM, CatBoost): strong on tabular data, fast, little tuning.
- **Random forest or extra trees:** a simple, sturdy baseline.
- **Multilayer perceptron (MLP):** a plain neural network that the existing attack code can attack directly.
- **Sequence or attention models** (CNN-LSTM, BiLSTM, TabTransformer, FT-Transformer): closer to the paper's style.
- **Ensembles,** for example the CNN with boosted trees by soft voting.

### Plan

1. **Set up:** unpack `pay3.tgz`, load one scenario, and reproduce the CNN baseline's test accuracy from `original-best.pt` (UAV should give 96.28%). This proves your data and metrics are right.
2. **Train the candidates** on `train_x`/`train_y` and tune on `val_x`/`val_y` only. Use class weights or balanced sampling, because the classes are very uneven. Cover all three scenarios.
3. **Repeat each final model with seeds 42, 43 and 44** and report mean ± standard deviation.
4. **Score on the test set once:** accuracy, macro F1, per-class precision, recall and F1, and the confusion matrix. Watch the rare classes, DoS and de-authentication.
5. **Test robustness at ε = 0.03:**
   - *Neural models (MLP, LSTM, transformers):* attack them directly with FGSM and BIM (10 steps, α = 0.003), as `full-input-runner.py` does for the CNN. Report robust % over the rows the model got right.
   - *Tree models, which have no gradients:* use **transfer attacks**. Build FGSM and BIM examples on the original CNN and feed them to your model; this is the scoring the paper uses for retrained models. Optionally add a black-box attack from ART (such as HopSkipJump) on a sample.
6. **Write it up** in your folder (see [deliverables](#-deliverables-for-each-part)) and compare with the baseline table.

### What counts as an improvement

- Higher **mean macro F1 over three seeds** than the CNN baseline on at least two of the three scenarios, by more than the seed-to-seed spread.
- Robust % at ε = 0.03 **no lower** than the CNN's, or a clear explanation of the trade-off.
- For GCS, **less variation across seeds** is a useful result on its own.
- Training time and model size reported, so speed can be compared too.

---

## 🟪 Part C · Feature selection

**Team:** Farah, Maryam · **Folder:** [`final-results/03-feature-selection/`](../final-results/03-feature-selection/README.md) (one subfolder per scenario)

### Objective

Find a feature selection method that picks a better set of ten features than the paper's DIFS (IG + FPC or LIME + FPC). Better means that the ten features keep detection high when used alone, and that attacks limited to those ten features show the model's weak points at least as well as DIFS does.

### Candidates

The team has already found a candidate, noted as **"MR"**. Before starting, confirm the exact method and its reference with them (it may be **mRMR**, minimum Redundancy Maximum Relevance, but check). Other options worth comparing:

- **Filter methods:** mutual information, chi-square, ANOVA F-test, ReliefF.
- **Wrapper methods:** recursive feature elimination (RFE), sequential forward selection.
- **Model-based methods:** SHAP values, permutation importance, Boruta, L1-regularised models.

### Plan

1. **Set up:** unpack `pay3.tgz` and read the existing DIFS lists (`top10.csv`, `lime-top10.csv`) and [Figures 9–11](../final-results/01-reproduction/independent/README.md#3-independent-feature-selection--figures-911).
2. **Use the same eligible features as DIFS.** Identifier and clock columns were excluded so the model can't memorise them: [UAV](../final-results/01-reproduction/independent/uav/excluded.csv) · [AP](../final-results/01-reproduction/04-difs/01-access-point/phase-2/excluded.csv) · [GCS](../final-results/01-reproduction/04-difs/03-gcs/colab/excluded.csv).
3. **Run each method on training data only,** with validation for any tuning, and keep the **top 10**, the paper's budget. Save each list as a CSV with columns `rank,feature`, using the names in `feature_names.json`.
4. **Compare the lists** with DIFS: overlap with the IG and LIME top tens, and stability across seeds or data subsamples.
5. **Test 1 · detection with ten features:** train the same CNN (`model_defs.py`) or a simple model on only the ten features, with three seeds, and compare accuracy and macro F1 with the full CNN and with DIFS's ten.
6. **Test 2 · attacks on the ten features:** run `difs-robustness-runner.py` at ε = 0.03 with your list in place of a DIFS list. Pass your CSV as `--ig` with `--methods "IG + FPC"` (keep `--lime` pointing at the existing `lime-top10.csv`, which the runner requires but won't use), write to its own `--out` folder, and label it with your method's name in the write-up. Report Initial and Retrained robust % beside the DIFS cells in the baseline table.
7. **Write it up** in your folder.

### What counts as an improvement

- Ten features that give **higher mean macro F1 over three seeds** than DIFS's ten, on at least two scenarios.
- **More stable** lists (bigger overlap between seeds), especially for GCS, where IG and LIME share only 3 of ten.
- Attack results **at least as informative** as DIFS. DIFS attacks barely hurt the original model (98.65–99.89% robust), so a list that exposes more weakness is useful, as long as the retrained model still holds above 99% by transfer.
- Run time per method reported.

---

## 📦 Deliverables for each part

In each scenario folder of your part:

| File | Contents |
|---|---|
| `README.md` | What you tried and why, a results table against the baseline, and what didn't work |
| `results.csv` | One row per method × seed × scenario: accuracy, macro F1, robust % (and the feature list, for Part C) |
| `settings.json` | Every setting and library version |
| Code or notebook | Enough to rerun the work |
| Plots | Optional, as PNG |

Commit under your own name. Small, frequent commits are better than one big one.

## 📚 Glossary

| Term | Meaning |
|---|---|
| FGSM | Fast Gradient Sign Method: a one-step attack that nudges every input by ±ε |
| BIM | Basic Iterative Method: FGSM in 10 small steps (α = 0.003), kept within ±ε |
| ε (epsilon) | The largest nudge allowed, on standardized inputs; 0.03 in the paper |
| DIFS | The paper's dual-impact feature selection: explainability score combined with FPC, top 10 |
| IG, LIME | Two explainability methods used to score features |
| FPC | Feature Perturbation Contribution: how much macro F1 drops when a feature is disturbed |
| Robust % | Share of initially correct test rows that stay correct under attack |
| ASR | Attack success rate = 100 − robust % |
| Transfer scoring | Attacks built on one model and tested on another (the paper's method for retrained models) |
| White-box | Attacks built against the model being tested |
| Macro F1 | F1 averaged over classes, each class counting equally, so rare classes matter |

## 🗺️ Where things are

```text
docs/HANDOFF.md                         ← this file
final-results/01-reproduction/          Part A (finished, don't edit)
  CONCLUSIONS.md · Part-A-Report.pdf    short and illustrated summaries
  01-access-point/ 02-uav/ 03-gcs/      clean CNN runs and split files
  independent/                          Figures 9–11 and DIFS lists
  06-robustness/                        Tables 12–19, code and verified results
final-results/02-supervised-learning/   Part B (Omar, Yusuf, Ismail)
final-results/03-feature-selection/     Part C (Farah, Maryam)
scripts/ · tests/ · reports/            preprocessing pipeline
```

Questions about Part A, the data or the starting kit: ask Mohamed.
