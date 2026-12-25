"""Youssef: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. Build the forest
# From: ml-discussion/random-forest/AP-UAV2/2-ap_random_forest.py, lines 56-58
# ======================================================================
def fit(x, y, weight, seed, trees):
    return RandomForestClassifier(n_estimators=trees, min_samples_leaf=2, max_samples=0.5,
                                  class_weight=weight, n_jobs=-1, random_state=seed).fit(x, y)


# ======================================================================
# 2. Load the same data as the CNN
# From: ml-discussion/random-forest/AP-UAV2/2-ap_random_forest.py, lines 162-167
# ======================================================================
with np.load(pk / "training-cohorts.npz") as d:
    tx, ty, vx, vy = (d[k] for k in ["train_x", "train_y", "val_x", "val_y"])
with np.load(pk / "test-cohort.npz") as d:
    x, y = d["x"], d["y"]
tx, vx, x = (v.astype(np.float32) for v in (tx, vx, x))
ty, vy, y = (v.astype(np.int64) for v in (ty, vy, y))


# ======================================================================
# 3. Try two forests and keep the better one
# From: ml-discussion/random-forest/AP-UAV2/2-ap_random_forest.py, lines 175-179
# ======================================================================
options = {}
for w in [None, "balanced_subsample"]:
    m = fit(tx, ty, w, seed, a.trees)
    options[f1_score(vy, m.predict(vx), average="macro")] = (w, m)
weight, rf = options[max(options)]  # chosen on validation only


# ======================================================================
# 4. Test and save the results
# From: ml-discussion/random-forest/AP-UAV2/2-ap_random_forest.py, lines 180-182
# ======================================================================
pred = rf.predict(x)
clean = dict(accuracy=100 * accuracy_score(y, pred), **pr(y, pred), macro_f1=100 * f1_score(y, pred, average="macro"))
pd.DataFrame(confusion_matrix(y, pred)).to_csv(out / "confusion.csv", index=False)
