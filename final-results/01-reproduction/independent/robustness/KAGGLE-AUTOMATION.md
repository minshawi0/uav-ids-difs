# Kaggle full-input queue

As of 2026-12-19, AP's four full-input conditions have measured outcomes. The corrected runner completed AP BIM on Kaggle after fixing the non-C-contiguous augmentation hash. Do not rerun AP by default. The runner implements an independent offline tensor-space protocol, not verified exact paper settings. See [canonical handoff](../../../../docs/HANDOFF.md) for the methodology audit gate and current plan. It preserves the declared training protocol (same static augmentation, weights, learning rate, batch sizes, validation selection and patience), and uses the explicitly recorded true-label policy. Earlier CPU initial label policy remains unverified.

## Historical completed job: AP BIM only (do not rerun)

Attach the private training bundle containing `training-cohorts.npz`, `original-best.pt`, and trusted `model_defs.py`, plus the separate `test-cohort.npz` dataset. Enable one CUDA device and install ART 1.20.1. Place the runner and AP manifest in /kaggle/working. Check input hashes through --dry-run, then execute:

```bash
python -u kaggle-robustness-runner.py --bundle <training-directory> --test <test-cohort.npz> --manifest ap-kaggle-manifest.json --out /kaggle/working/AP-BIM-queue --families BIM --skip-initial
```

The separate output folder prevents overwriting completed FGSM work. The runner trains a BIM-specific model and scores its held-out evaluation. It emits a per-job manifest, settings, history, model checkpoint, full optimizer/scheduler/RNG checkpoint, correctness records and summary. Training never loads the test tensors. If interrupted, restart with the same files, options, GPU/software and preserved output directory; regeneration must match the recorded augmentation digest or resumption is rejected. No modified inputs are saved. Completed jobs are skipped only after checking their recorded artifact digest. The notebook filesystem is ephemeral; save or download outputs between sessions and reattach/copy them into the same working directory on restart.

## Remaining jobs — only after audit

UAV/GCS private bundles were prepared and verified on Linux on December 19 (see handoff). Do not use the legacy parquet or rebuild completed bundles. After the methodology audit permits proceeding, copy the completed GCS and UAV folders into private Kaggle datasets. Each contains the training and test NPZs, original weights, model definitions, manifest, and preparation provenance. Attach one case at a time, verify the manifest scenario and input file hashes with --dry-run, then run the corrected runner (revision ca79633a354ae3e7a09821849b709b76ae17fe29 or verified successor) with both families and without --skip-initial. Use separate case output folders. AP has zero outstanding full-input cells; UAV and GCS have four each. Do not invent manifests or model definitions. The 24 DIFS-based conditions are separate and not automated here: settle the offline method-specific protocol and its validity limits first. No real-world traffic or functionality-preservation claims.

Scoring: summary includes conditional robust percentage among initially clean-correct observations, unconditional evaluated accuracy, and success rate. Independently validate paired identity, coverage, metadata and results against score.py. Keep previous records; no numerical matching to the paper. Record timing as implementation/runtime-specific, not comparable hardware performance automatically.
