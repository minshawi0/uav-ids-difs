# What the paper specifies for Tables 12–17

[← Robustness phase](../README.md) · Source: Alsaraireh et al., *Drones* 2026, 10, 503 ([DOI](https://doi.org/10.3390/drones10070503)). Section numbers refer to the published article.

This page lists every setting the robustness tables depend on, where the paper states it, and what each of our rounds used. A setting the paper doesn't state is marked **not stated**, and our choice for it is an assumption.

## Settings side by side

| Setting | Where in the paper | Paper | Round 1 (ε = 0.1) | Round 2 (ε = 0.03) |
|---|---|---|---|---|
| Perturbation bound ε | Table 8 | **0.03** | 0.1 ⚠️ predeclared before the table was confirmed | **0.03** ✅ |
| BIM step α | §2.3, Eq. 5 | α = ε / T | 0.01 | **0.003** = 0.03 / 10 ✅ |
| BIM iterations T | §2.3 | **not stated** | 10 (assumption) | 10 (assumption) |
| FGSM | §2.3 | one signed step of size ε | same | same |
| Norm | §2.3 | L∞ (sign of the gradient) | same | same |
| Input space | §4.2.1 | standardized features | standardized tensors | standardized tensors |
| Label used to craft attacks | not stated | — | true label | true label |
| Retraining epochs | Table 8, §4.5 | **10** | up to 20, patience 5 ⚠️ | **up to 10**, patience 5 ✅ |
| Early-stopping patience | Table 8 | 5 | 5 | 5 |
| Batch size | Table 8 | 2048 | 2048 | 2048 |
| Learning rate | Table 8 | 0.001 | 0.001 (Adam) | 0.001 (Adam) |
| Dropout | Table 8 | 0.3 | 0.3 | 0.3 |
| Retraining data | §4.5 | clean training data + adversarial samples, re-split 70/15/15 | clean training rows + one adversarial copy each, original validation split | same as round 1 |
| How the retrained model is scored | §4.5, Fig. 7 | re-evaluated on adversarial and clean test samples made for the original model | white-box (primary) and transfer | **transfer (primary)** and white-box |
| Seeds | §5.3 | three seeds, mean ± std | one seed (42) | seed 42 now; 43 and 44 in an optional second section |
| DIFS features perturbed | §4.4, Eq. 9 | top-10 DIFs only | top 10 | top 10 |
| DIFS bound | §4.4, Eqs. 10–11 | clip to class-cluster mean ± 1 std (µc, σc) | true-class training mean ± 1 std, intersected with the ε ball | same |

✅ matches the paper · ⚠️ differs from the paper

## Three things worth knowing

**ε was the biggest open question, and the paper settles it.** Table 8 gives an adversarial perturbation bound of 0.03. Round 1 used 0.1, which was the predeclared assumption in the runner before the PDF was available. An attack three times larger explains most of why round 1's Initial full-input scores sit 14–39 points below the paper.

**The paper scores retrained models by transfer.** Section 4.5 builds the adversarial samples once, against the original model, adds them to the clean training data, re-splits the combined set 70/15/15, retrains for 10 epochs and re-evaluates. The test samples are therefore crafted against the original model and replayed against the hardened one. That is a transfer evaluation. A white-box attack, crafted against the hardened model itself, is a harder test that the paper does not report. Both are shown in our tables, with transfer as the primary Retrained score.

**Two details remain assumptions.** The paper gives α = ε/T but not T, so T = 10 is ours. Equation 11 clips to the mean and standard deviation of feature *i* "within the attack class c's cluster". We use the true class's training mean and standard deviation, which is the same thing when each class is treated as one cluster.
