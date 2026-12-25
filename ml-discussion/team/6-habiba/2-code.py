"""Habiba: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. CNN: importance with Integrated Gradients
# From: final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb
# ======================================================================
ig=IntegratedGradients(net)
attr,delta=ig.attribute(x,baselines=0.,target=y,n_steps=256,internal_batch_size=len(x),return_convergence_delta=True)
assert torch.isfinite(attr).all()
scores=pd.Series(attr.abs().mean(0).flatten().numpy(),index=names).loc[eligible].sort_values(ascending=False)
ranking=scores.rename_axis('feature').reset_index(name='mean_absolute_IG')
ranking['normalized_MPI']=(scores.values-scores.min())/(scores.max()-scores.min() or 1)


# ======================================================================
# 2. CNN: the second score, FPC
# From: final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb
# ======================================================================
rows=[]
for feature in eligible:
    frame=subset.copy()
    frame[feature]=refs[feature]
    score=macro(frame)
    rows.append(dict(feature=feature,baseline_macro_f1=baseline,comparison_macro_f1=score,FPC=baseline-score))


# ======================================================================
# 3. CNN: join the two scores
# From: final-results/01-reproduction/04-difs/02-uav/UAV-DIFS.ipynb
# ======================================================================
rank["normalized_FPC"]=(rank.FPC-rank.FPC.min())/span
rank["combined_score"]=.5*rank.normalized_MPI+.5*rank.normalized_FPC


# ======================================================================
# 4. Forest: importance with SHAP
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 107-110
# ======================================================================
sv = shap.TreeExplainer(rf, data=np.zeros((1, x.shape[1])), feature_perturbation="interventional",
                        model_output="raw").shap_values(x, check_additivity=False)
sv = np.stack(sv, -1) if isinstance(sv, list) else sv  # rows, columns, classes
shap_mpi = np.abs(np.stack([sv[i, :, cls[c]] for i, c in enumerate(y)])).mean(0)


# ======================================================================
# 5. Forest: importance with LIME
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 114-120
# ======================================================================
explainer = LimeTabularExplainer(tx, feature_names=names, discretize_continuous=False, random_state=seed)
lime = np.zeros(len(names))
for row, c in zip(x, y):
    e = explainer.explain_instance(row, rf.predict_proba, labels=[cls[c]],
                                   num_samples=1024, num_features=len(names))
    for j, w in e.as_map()[cls[c]]:
        lime[j] += abs(w) / len(x)


# ======================================================================
# 6. Forest: FPC
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 90-96
# ======================================================================
macro = lambda a: f1_score(y, rf.predict(a), average="macro", zero_division=0)
base, out = macro(x), []
for j in cols:
    changed = x.copy()
    changed[:, j] = centres[:, j]
    out.append(base - macro(changed))
return np.array(out)


# ======================================================================
# 7. Forest: final score and top 10
# From: ml-discussion/random-forest/UAV-UAV1/2-uav_random_forest.py, lines 124-130
# ======================================================================
for method, mpi in [("SHAP + FPC", shap_mpi), ("LIME + FPC", lime)]:
    score = 0.5 * norm(mpi[cols]) + 0.5 * norm(fpc)
    table = pd.DataFrame(dict(feature=eligible, mpi=mpi[cols], fpc=fpc, score=score))
    table = table.sort_values(["score", "feature"], ascending=[False, True]).reset_index(drop=True)
    table.insert(0, "rank", range(1, len(table) + 1))
    table.to_csv(out / f"difs-{method.split()[0].lower()}.csv", index=False)
    tops[method] = table.feature[:10].tolist()
