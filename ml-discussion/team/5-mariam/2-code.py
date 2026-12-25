"""Mariam: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. Choose the forest, then test
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 174-182
# ======================================================================
print(f"== {s} seed {seed}: clean training", flush=True)
options = {}
for w in [None, "balanced_subsample"]:
    m = fit(tx, ty, w, seed, a.trees)
    options[f1_score(vy, m.predict(vx), average="macro")] = (w, m)
weight, rf = options[max(options)]  # chosen on validation only
pred = rf.predict(x)
clean = dict(accuracy=100 * accuracy_score(y, pred), **pr(y, pred), macro_f1=100 * f1_score(y, pred, average="macro"))
pd.DataFrame(confusion_matrix(y, pred)).to_csv(out / "confusion.csv", index=False)


# ======================================================================
# 2. Precision and recall for every class
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 36-38
# ======================================================================
def pr(y, p):
    return dict(macro_precision=100 * precision_score(y, p, average="macro", zero_division=0),
                macro_recall=100 * recall_score(y, p, average="macro", zero_division=0))


# ======================================================================
# 3. The columns we don’t trust
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 171-172
# ======================================================================
banned = set(pd.read_csv(a.repo / EXCLUDED[s]).excluded_feature)
eligible = [n for n in names if n not in banned]


# ======================================================================
# 4. Extra check: train without those columns
# From: a separate check on the UAV data, run on 25 December 2026
# ======================================================================
for tag,cols in (('all 44',names),('no identifiers',[n for n in names if n not in ban])):
    X={k:v[cols].to_numpy('float32') for k,v in D.items()};Y={k:v.label.to_numpy() for k,v in D.items()}
    best=None
    for w in (None,'balanced_subsample'):
        t=time.time();m=RandomForestClassifier(100,min_samples_leaf=2,max_samples=.5,class_weight=w,n_jobs=6,random_state=42).fit(X['train'],Y['train'])
        f=f1_score(Y['val'],m.predict(X['val']),average='macro');print(tag,w,'val F1',round(f,5),round(time.time()-t),'s',flush=True)
        if best is None or f>best[0]:best=(f,w,m)
    m=best[2];p=m.predict(X['test']);y=Y['test']
    print(tag,len(cols),'weight',best[1],'TEST acc %.4f F1 %.4f errors %d'%(accuracy_score(y,p)*100,f1_score(y,p,average='macro')*100,(p!=y).sum()))
