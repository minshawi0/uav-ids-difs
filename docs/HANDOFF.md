# Research handoff — Part A only

Updated 2026-12-19 (end of day). Repository [minshawi0/uav-ids-difs](https://github.com/minshawi0/uav-ids-difs), branch `main`. Paper: [Drones 2026, 10, 503](https://doi.org/10.3390/drones10070503). Resume on 2026-12-20. This file supersedes earlier stopping instructions; [historical handoff](https://github.com/minshawi0/uav-ids-difs/blob/03b4ce3688edfa96178f25b68bb2a9c6e3543d97/docs/HANDOFF.md) remains available.

## Update · 19 December 2026, evening

- **All 36 robustness cells measured at ε = 0.1** ([round 1](../final-results/01-reproduction/06-robustness/round-1-eps-0.1/README.md)). 32 ran on a Colab T4 after Kaggle refused the new account. Every cell passed hash, clean-count, setting and recount checks.
- **The paper's settings were confirmed from the PDF:** ε = 0.03, retraining 10 epochs (Table 8), BIM α = ε/T (§2.3), and transfer-style scoring of retrained models (§4.5). See [paper settings](../final-results/01-reproduction/06-robustness/method/PAPER-SETTINGS.md).
- **The AP pilot Initial cells were rerun** with the verified true-label policy: 63.83% (FGSM) and 55.71% (BIM), against the pilots' 63.61% and 55.64%.
- **Round 2 (ε = 0.03, all 36 cells) is running.** The Colab notebook for it is [`uav-ids-robustness-v3.ipynb`](../final-results/01-reproduction/06-robustness/code/round-2/uav-ids-robustness-v3.ipynb).
- **Next:** verify round 2, rebuild Tables 18–19 and write the conclusions.

## Rules and scientific scope

- Complete **Part A only**, independent reproduction. Parts B/C are not authorized. Preserve every historical run, model, result and negative finding. Do not force numerical agreement or routinely retrain completed models.
- Offline standardized model-input robustness, not functional traffic or real-world evasion. No raw traffic or altered tensors exported/published. Keep private data/checkpoints private; publish only authorized scores, correctness flags and provenance.
- Use fixed held-out cohorts, no test data for training/model selection. Distinguish clean accuracy, conditional robustness among clean-correct examples, ASR (=100−conditional robustness) and unconditional evaluated accuracy. Unmeasured fields stay blank.
- Compare independently with published numbers; report differences in percentage points and assumptions. Give one execution step at a time. Commit validated updates to main.

## Completed as of end of day

| Scenario / selected checkpoint | Train | Val | Test | Clean correct | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|
| AP R2 | 441867 | 63124 | 126248 | 121189 | 95.99% | 94.63% |
| UAV R2 | 594339 | 83713 | 169513 | 163213 | 96.28% | 85.97% |
| GCS R4 42a A | 261743 | 37369 | 74779 | 67550 | 90.33% | 67.36% |

All frozen clean confusion matrices reproduced; feature ranking IG+FPC and LIME+FPC top tens (Figures 9–11) consolidated. Top-ten overlap AP 9, UAV 8, GCS 3. UAV duplication sensitivity (103 excluded test observations: 96.28% accuracy, 85.59% macro F1), GCS header shift/unstable seeds, retrospective model selection, weak LIME fit and FPC interpretation remain limitations. See [report](../final-results/01-reproduction/independent/README.md). Missing-data results are supplementary only.

### AP full-input results (4/36 measured)

| Family/state | Paper clean % | Ours clean % | Paper conditional robust % | Ours conditional robust % | Ours ASR % |
|---|---:|---:|---:|---:|---:|
| FGSM initial | 95.23 | 95.99 | 95.64 | 63.61 | 36.39 |
| FGSM retrained | 93.97 | 96.10 | 99.63 | 45.50 | 54.50 |
| BIM initial | 96.17 | 95.99 | 94.51 | 55.64 | 44.36 |
| BIM retrained | 95.44 | 96.07 | 99.91 | 43.34 | 56.66 |

FGSM GPU training: 16 epochs, best 11, clean 121322, newly incorrect 66123. BIM GPU training: 9 epochs, best 4, clean 121290, newly incorrect 68720. Both early-stopped by minimum weighted clean validation loss (patience 5). Paired IDs, hashes, counts and scorer arithmetic validated for downloaded hardened archives. Earlier CPU initial pilot label policy remains unverified. FGSM-trained/BIM evaluation (41.80% conditional) is supplementary, not the BIM-specific paper cell. Negative findings preserved; no claim that retraining reproduced the paper. [Exact comparison](../final-results/01-reproduction/independent/robustness/comparison.csv), [BIM evidence](../final-results/01-reproduction/independent/robustness/ap-bim-gpu-evidence.json). Checkpoints/results retained privately in AP-FGSM-hardened-results.zip, AP-hardened-evaluation-results.zip and AP-BIM-complete.zip.

### Latest stopping point: UAV and GCS bundles COMPLETE

Legacy parquet partitions do not match selected cohorts: **do not use**. GCS recovered from frozen GCS-Round-4-inputs.zip (SHA256 8feb79656d819bcf7713926580dda2860a13edf797800ef8fafa4df954134313); UAV rebuilt from original notebook with pandas parser compatibility guards. Preparation helper [fixed revision](https://github.com/minshawi0/uav-ids-difs/blob/107880f3e544417e164eef14366dde054550ff41/final-results/01-reproduction/independent/robustness/prepare-kaggle-cohorts.py) ran successfully per user terminal output. Verified all partition row-ID digests, disjointness, feature/class order/supports, frozen model and ordered clean-correctness digests. GCS archive internal parquet hashes checked; **historical reference parquet byte hashes differ for all six files**. Do not claim byte-identical historical files.

Bundles exist on Linux at `~/uav-robustness/kaggle-packages/{GCS,UAV}/`. Each contains `training-cohorts.npz`, `test-cohort.npz`, `original-best.pt`, `model_defs.py`, `manifest.json`, `preparation-provenance.json`. User has not confirmed copying/uploading these to Kaggle. No UAV/GCS robustness outcomes yet.

## Environment

Proxmox VM 102 'clip-automation', Linux user qlex, four vCPU, 10 GiB assigned memory, 160 GiB disk (156 GiB root filesystem, 61 GiB free when checked); venv `~/uav-ids-venv`, repo `~/uav-ids-difs`. GPU passthrough abandoned after ROM byte delivery verified but driver initialization failed; VM restored without GPU. Do not troubleshoot it again for this project. Linux CPU torch 2.16.0+cpu, pyarrow installed. Kaggle one T4 used successfully (two available), torch 2.11.0+cu130, ART 1.20.1. [Runner](../final-results/01-reproduction/independent/robustness/kaggle-robustness-runner.py) corrected non-contiguous augmentation hashing and completed AP BIM. GPU time estimates are not benchmarks.

## Tomorrow — exact order (32 conditions outstanding)

1. **First: methodology audit (30–60 min initial estimate).** Compare paper §§6–7 and Tables 7/12–19 with existing runner, AP evidence and scoring: input space/scale, perturbation assumptions, label policy, denominator, retraining, checkpoint selection and cohort coverage. AP robust gaps are −32 to −57 pp vs paper; investigate without tuning to published targets. Flag unmatched settings explicitly. Prior AP initial label policy unverified. If material scientific error discovered, propose narrowly scoped correction before spending GPU quota; retain historical results. No new experiment until protocol checked.
2. Transfer the two already-prepared folders from Linux to Windows (use existing SSH access) and upload as private Kaggle datasets GCS-Robustness and UAV-Robustness. If another collaborator lacks access, securely transfer the six files per case; do not publish tensors, passwords or private archives. Verify manifest identity/hashes; no preprocessing rerun.
3. If protocol audit permits, run GCS then UAV full-input queues, two families each, both initial and matching retrained (8 remaining conditions). Follow [Kaggle instructions](../final-results/01-reproduction/independent/robustness/KAGGLE-AUTOMATION.md); verify dry runs and use separate output folders. Save outputs before session expiry. Validate paired scores and update comparison/evidence.
4. Agree a scientifically defensible offline DIFS protocol first; then AP, GCS, UAV (24 conditions). Do not treat top-ten lists alone as robustness results or claim functionality preservation. If a valid protocol cannot be specified, leave the cells unmeasured and explain.
5. Validate and publish authorized evidence; Table 18 grading thresholds and Table 19 metrics must be supported (no invented checkmarks, timing or interpretation). Finish figures, comparative report and conclusions. Parts B/C remain out of scope.

Target 4–9.5 hours overall including GPU time, contingent on audit, protocol and Kaggle quota; final comparison/conclusions 15–20 min draft estimate, evidence checks may take longer.

## Read first

- [Independent report](../final-results/01-reproduction/independent/README.md), [evidence map](../final-results/01-reproduction/independent/EVIDENCE.md), [published tables](../final-results/01-reproduction/independent/tables-12-17.csv).
- [Robustness README](../final-results/01-reproduction/independent/robustness/README.md), [comparison.csv](../final-results/01-reproduction/independent/robustness/comparison.csv), `score.py`, `test_score.py`, clean flags JSON, manifests and evidence files in the same folder.
- [Kaggle automation](../final-results/01-reproduction/independent/robustness/KAGGLE-AUTOMATION.md). Historical strict audit/roadmap are not current stopping instructions.

**Next action:** audit methodology and report findings; then obtain the already-created private GCS/UAV bundle files. No further work today.
