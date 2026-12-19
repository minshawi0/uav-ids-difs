# Research handoff — Part A

Updated 2026-12-19. Repository [minshawi0/uav-ids-difs](https://github.com/minshawi0/uav-ids-difs), branch `main`. Source [Drones 2026, 10, 503](https://www.mdpi.com/2504-446X/10/7/503).

## Latest milestone — AP BIM queue completed (supersedes preceding stopping point)

The corrected Kaggle full-input runner completed AP BIM-specific defensive training in 9 epochs, selected epoch 4 by minimum weighted validation loss, and evaluated 126,248 held-out rows. Clean correct 121,290 (96.072809%), newly incorrect 68,720, conditional robust 43.342403%, ASR 56.657597%, unconditional evaluated accuracy 41.640264%. Evaluation wall time 46.14 s (not a matched speed benchmark). Archive CRC, model hash, original clean digest, all ordered IDs, paired CSV hash and scorer arithmetic verified. See [BIM evidence](../final-results/01-reproduction/independent/robustness/ap-bim-gpu-evidence.json). All four AP full-input conditions are now measured under independent assumptions; earlier label-policy equivalence remains unverified. Two family-specific hardening runs yielded lower conditional robustness than reported initial pilots; preserve negative result. 32 family-matched conditions remain: 8 UAV/GCS full-input and 24 DIFS-specific. Do not count the supplementary FGSM-trained/BIM evaluated run as a separate paper cell.

Next: locate or rebuild selected UAV Round 2 and GCS Round 4 frozen partitions, validate original row assignments, class supports and frozen model baselines, prepare private Kaggle bundles and run both families. DIFS protocol remains to be agreed.

## Latest milestone — Kaggle GPU results (supersedes earlier stopping point)

AP FGSM GPU hardening completed 16 epochs (early stopping; epoch 11 selected on minimum weighted clean validation loss). Original and hardened clean held-out counts are 121,189 and 121,322 of 126,248, respectively. Both downloaded archives passed CRC; their checkpoint hash, ordered original clean CSV digest, paired coverage, flags and repository scorer agree. FGSM-trained model: FGSM conditional robustness 45.497931%, ASR 54.502069%; BIM cross-family conditional robustness 41.803630%, ASR 58.196370%. The prior initial CPU label policy is unverified. Do not mark the cross-family BIM evaluation as a BIM-trained condition; 3/36 family-matched independent results, one supplementary cross-family result. No claim of real-world functional validity. Evidence and exact executed GPU script saved in the robustness folder after authorization; binary checkpoints are retained in the user’s private archive.

Next: use [Kaggle automation](../final-results/01-reproduction/independent/robustness/KAGGLE-AUTOMATION.md) with the pinned AP manifest for the BIM-only queue, skipping prior initial evaluation. Runner syntax checked, not yet run on GPU. Prepare and verify UAV/GCS cohorts before their full-input queues; DIFS-specific 24 conditions remain gated on an agreed offline protocol. Preserve the negative result and all prior evidence.

Earlier milestones below are historical, not current stopping instructions.

## Permanent research decisions

- Part A independently reproduces the paper's general methodology and scientific findings. Comparable results are the goal. Exact private implementation details, architectures, seeds and feature identities are unnecessary unless differences invalidate the comparison.
- Keep the existing CNNs, preprocessing and compatible DIFS calculations. Redo work only for established material scientific errors. No routine retraining, forced numerical matching, fabricated measurements, unrelated experiments or author contact.
- Preserve all historical runs, checkpoints and reports. Missing-data robustness is supplementary and excluded from the main reproduction.
- Part B (improved supervised learning) and Part C (alternative feature selection) remain unauthorized. Complete Part A first.
- Report published values independently of measured results, document assumptions, keep unavailable measurements blank, and report differences in percentage points. Use automatic downloads/exports and give the user one execution step at a time.
- Commit completed work to `main`. The older strict reproduction audit is historical and its 31% evidence coverage does not measure practical completion.

## Verified progress

| Scenario | Selected model | Test records | Correct | Accuracy | Macro F1 |
|---|---|---:|---:|---:|---:|
| AP | R2 | 126,248 | 121,189 | 95.99% | 94.63% |
| UAV | R2 | 169,513 | 163,213 | 96.28% | 85.97% |
| GCS | R4 42a A | 74,779 | 67,550 | 90.33% | 67.36% |

All three frozen models reproduced their saved confusion matrices entry for entry on CPU without retraining. GCS is unstable across repeated runs. The selected scores are retrospective comparisons and do not constitute exact reproduction.

UAV DoS capture duplication was investigated. Distinct groups account for 3,213 records. Removing 103 overlapping or repeated test observations in a fixed-model sensitivity check leaves 96.28% accuracy and 85.59% macro F1. The original selected model and cohort remain preserved. Normal counts differ by source/deduplication convention. GCS header shifts remain a limitation; use positional interpretation where physical meanings are uncertain.

Both IG+FPC and LIME+FPC top-ten figures (9–11) are consolidated. Top-ten overlap is UAV 8, AP 9, GCS 3. LIME surrogate fit is weak, the attribution samples are approximately class-balanced, and FPC is a model sensitivity proxy; functionality preservation is unverified.

**Robustness is the active stage.** All 36 published conditions in Tables 12–17 are transcribed for comparison. Independent conditions: two AP initial-model tensor-space pilots reported by the user and locally scored; 34/36 conditions remain without reported outcomes. Table 18 grades and Table 19 trade-offs cannot yet be claimed. The paired-outcome scorer passed five unit tests. No new model training or adversarial outcomes were produced. Historical missing-data ZIPs are preserved separately.

## Relevant files

Paths below are relative to the repository root.

- `scripts/preprocess.py`, `scripts/preproc_lib.py` — preprocessing.
- `final-results/01-reproduction/01-access-point/round-2/` — AP selected run.
- `final-results/01-reproduction/02-uav/round-2/` — UAV selected run.
- `final-results/01-reproduction/03-gcs/round-4/42a/A/` — GCS selected run.
- `final-results/01-reproduction/04-difs/` — original attribution and ranking work.
- `final-results/01-reproduction/05-robustness/` — supplementary missing-data work; excluded from main claims.
- `final-results/01-reproduction/independent/` — current consolidated report (README.md), evidence map (EVIDENCE.md), inventory, paired ranking notebook (Paired-DIFS.ipynb), figures, material preprocessing investigations and tables-12-17.csv.
- Within the independent directory, `robustness/` contains README.md, Clean-outcomes.ipynb, AP/UAV/GCS clean JSON flags, Robustness-Scores.ipynb, score.py, test_score.py, comparison.csv and paired-template.csv.
- `docs/REPRODUCTION-AUDIT.md` and `docs/REPRODUCTION-ROADMAP.md` — historical strict audit and roadmap. Current decisions above supersede the exact-reproduction requirement.

## Linux setup and exact stopping point

User-reported machine has 16 GB RAM and is accessed on the local network as `qlex@192.168.1.13`. The user executes commands manually; Codex installation was abandoned.

**Completed (user reported):** transferred and unzipped `Clean-outcomes.zip` on Linux, downloaded the repository, checked Python (3.14.4), and confirmed there is no NVIDIA GPU. The uploaded ZIP was independently verified before transfer; all six files matched the reference and all three CSV digests matched. No remote filesystem or execution was independently inspected. CPU scoring is feasible; dependencies have not been checked.

**Blocker confirmed (user reported):** only the existing CNN models and `Clean-outcomes.zip` are available; no paired adversarial evaluation records or hardened checkpoints. At that point the 36 independent robustness conditions were unmeasured.

**Priority confirmed:** user chose to continue adversarial robustness before finishing the other Part A work. Review of the consolidated report, evidence inventory, Tables 12–17 reference, scoring code and AP Round 2 notebook confirmed that all 18 inventoried checkpoints are clean models; no paired condition has been measured. AP Round 2 is a sensible first pilot because its clean baseline is stable relative to GCS. Start with its full-input initial-model comparison before any hardened or DIFS comparisons. No new experiment has been run.

**Dependency check completed (user supplied terminal output):** torch, numpy, pandas, sklearn and joblib are all unavailable in the Linux Python 3.14.4 environment.

**Environment setup milestone (user reported successful):** isolated environment `~/uav-ids-venv`, CPU PyTorch and required dependencies installed and imported using the supplied commands. Exact package versions and thread count have not been supplied.

**AP source and model integrity milestone (user supplied terminal output):** downloaded `~/uav-robustness/ap/ap.zip` and extracted the CSV. The CSV SHA-256 matches `part1/AP-Round-2.ipynb` (0bb302fc1aeea8b0087adfbd8b11f4d1a7b58ff32da1a9e0df6ca9b93f89f603). The selected checkpoint and test row file Git blob IDs match (571ddf2f3adbb7ceb238fae55ef662164504497a and 7f6f544511b2cb1bc6f9e03f7347addcbe18756b).

**Local preparation attempt:** failed in the notebook's `to_numeric` parser with the installed pandas rejecting an empty assignment to a float64 Series. No test cohort was exported. Retry locally by guarding the hexadecimal and unit assignments against empty selections and casting the hexadecimal conversion to float; this is a compatibility adjustment, not a preprocessing-method change. Preserve the original notebook on main.

**AP local cohort milestone (user reported):** compatibility-adjusted parser completed; the script verified the original feature order, 126,248 × 50 test shape and all 11 class supports, and exported `~/uav-robustness/ap/test-cohort.npz`. This is not a robustness measurement. Environment versions remain unrecorded.

**AP local verification milestone (user reported all expected results matched):** frozen CPU CNN produced 121,189 correct of 126,248; all 126,248 clean correctness flags and the confusion matrix matched the existing reference. The pandas compatibility adjustment did not affect these checked results. Exact library versions were not supplied. Local preparation for the AP initial model is complete.

**Offline evaluator setup (user reported done):** ART installed/imported in the Linux virtual environment; version not supplied. The next experiment is the AP full-width initial frozen-model tensor-space pilot (Table 13 family), with a predeclared standardized-space radius of 0.1 as an independent assumption, not a verified paper setting. No operational packet generation, semantic validity claims or feature-specific evasion constraints; retain only paired correctness flags and opaque provenance. The paper itself distinguishes its all-feature baseline from valid traffic. No results yet.

**ART model adapter milestone (user reported done):** initialized the CPU ART classifier around the frozen AP CNN with the local 126,248 × 50 cohort and 11 classes. No evaluated outcomes yet.

**First AP tensor-space pilot (user supplied terminal output):** full-input initial FGSM, 126,248 observations, 121,189 clean correct, 44,102 newly incorrect (inferred from the reported ASR and denominator), clean accuracy 95.99280780685635%, conditional robust accuracy 63.60890839927716%, ASR 36.39109160072284%. Output `~/uav-robustness/ap/AP-FGSM-initial.csv`. Table 13 published robust score 95.64%, a local difference of −32.0311 percentage points; no forced numerical matching. Protocol radius is an independent assumption; functionality preservation is not established. One pilot reported by user; local scorer validation subsequently passed (below). Do not claim all 36 conditions are complete.

**First paired-record validation milestone (user supplied scorer output):** VALIDATION PASSED, all row IDs and clean flags match, 44,102 new errors confirmed. ART 1.20.1. Paired CSV SHA-256 `4685f623f27c954302c978f1889e5ba1e4b88bbab9f60c9a7c1c14a3ebe3d6d0`; scored row saved locally as `~/uav-robustness/ap/AP-FGSM-scored.csv`. Remote file and execution not independently inspected. One of 36 conditions now has user-reported, locally validated independent tensor-space pilot evidence, not an exact reproduction; 35 remain unmeasured.

**AP initial BIM tensor-space pilot (user supplied scorer output):** 126,248 paired observations, 121,189 clean correct, 53,757 new errors, clean 95.992808%, conditional robust 55.642014%, ASR 44.357986%. Published robust 94.51%, local difference −38.867986 pp. Protocol `tensor-space-eps0.1-step0.01-iter10-art1.20.1`; independent settings, not verified paper settings. Local paired file `~/uav-robustness/ap/AP-BIM-initial.csv`, SHA-256 `684cded122496bb8d96ff9e9e95b557f2f3a9df0967ba29593fc0c24d79eb081`; scored file `AP-BIM-scored.csv`. Remote records not independently inspected. Two initial AP pilots reported and scored; 34 conditions remain unmeasured. No claim of functionality preservation.

**Local AP training/validation cohort milestone (user supplied terminal output):** `~/uav-robustness/ap/training-cohorts.npz` contains 441,867 × 50 training and 63,124 × 50 validation inputs, with disjoint saved train/val/test indices and original feature order checked. No retraining yet. Original test cohort remains unchanged.

**Linux hardware confirmed (user supplied output):** Intel Xeon E3-1505M v6 at 3 GHz, four available physical cores/threads, 11 GiB visible RAM (8.5 GiB available at check), 4 GiB swap unused, PyTorch OpenMP/MKL already uses all four threads. User explicitly prefers this Linux machine, not Colab. No 100× CPU speedup can be promised. Cache data, automate experiments, and benchmark batch throughput before changing execution settings. Keep scientific parameters/data coverage fixed.

**CPU benchmark (user supplied output):** samples/s for synthetic forward/backward at batch sizes 128/256/512/1024/2048: 5975.4 / 5576.7 / 5495.2 / 4217.5 / 3003.8. Adopt 128 for evaluation/augmentation throughput; do not change original training batch 2048 on this evidence. The measured throughput is synthetic and not a guarantee of training duration.

**Next step:** pull the new `final-results/01-reproduction/independent/robustness/ap-harden-fgsm.py` (commit 17009e7e174867758e0e456959166f515f8f41d6; syntax checked, not executed). Run from repo root in `~/uav-ids-venv`. Independent defensive protocol: same AP checkpoint initialization, static equal clean/model-space FGSM training augmentation in RAM only (training rows only, radius 0.1), weighted loss, Adam 0.001, seed 42, training batch 2048, up to 20 epochs, validation patience 5, minimum weighted clean validation loss selection. No test use during training; no modified inputs saved or operational traffic claims. Outputs are a new `~/uav-robustness/ap/hardened-fgsm/` directory with `settings.json`, `history.csv` and `best.pt`; original files untouched. User must report completion and checkpoint hash. This protocol is an independent assumption and the paper’s exact hardening settings are unverified. CPU scoring can use the existing code once valid authorized paired evaluation outcomes exist. Do not substitute clean records or missing-data results for adversarial measurements.

After robustness is resolved, finish the presentation and remaining paper comparisons, retaining documented limitations. Do not start Parts B or C without explicit authorization.
