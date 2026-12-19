# Kaggle full-input queue

The GPU run has already produced a verified AP FGSM-trained checkpoint and two held-out evaluations. Do not rerun those by default. The new runner is a separate, independent offline tensor-space implementation. Syntax checked, not yet executed end to end on Kaggle. It preserves the declared training protocol (same static augmentation, weights, learning rate, batch sizes, validation selection and patience), and uses the explicitly recorded true-label policy. Earlier CPU initial label policy remains unverified.

## First job: AP BIM only

Attach the private training bundle containing `training-cohorts.npz`, `original-best.pt`, and trusted `model_defs.py`, plus the separate `test-cohort.npz` dataset. Enable one CUDA device and install ART 1.20.1. Place the runner and AP manifest in /kaggle/working. Check input hashes through --dry-run, then execute:

```bash
python -u kaggle-robustness-runner.py --bundle <training-directory> --test <test-cohort.npz> --manifest ap-kaggle-manifest.json --out /kaggle/working/AP-BIM-queue --families BIM --skip-initial
```

The separate output folder prevents overwriting completed FGSM work. The runner trains a BIM-specific model and scores its held-out evaluation. It emits a per-job manifest, settings, history, model checkpoint, full optimizer/scheduler/RNG checkpoint, correctness records and summary. Training never loads the test tensors. If interrupted, restart with the same files, options, GPU/software and preserved output directory; regeneration must match the recorded augmentation digest or resumption is rejected. No modified inputs are saved. Completed jobs are skipped only after checking their recorded artifact digest. The notebook filesystem is ephemeral; save or download outputs between sessions and reattach/copy them into the same working directory on restart.

## Subsequent jobs

Prepare UAV and GCS bundles from the selected frozen CNNs and established disjoint train/validation/test cohorts, with a trusted matching model factory (model(width, classes)), pinned file hashes, and verified shapes and clean baselines. Use the same runner with both families and without --skip-initial. Do not invent manifests or model definitions. AP has one family-matched all-input cell outstanding; UAV and GCS have four each. The 24 DIFS-based conditions are separate and not automated here: settle the offline method-specific protocol and its validity limits first. No real-world traffic or functionality-preservation claims.

Scoring: summary includes conditional robust percentage among initially clean-correct observations, unconditional evaluated accuracy, and success rate. Independently validate paired identity, coverage, metadata and results against score.py. Keep previous records; no numerical matching to the paper. Record timing as implementation/runtime-specific, not comparable hardware performance automatically.
