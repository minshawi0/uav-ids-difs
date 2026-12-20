# Research handoff · Part A

Updated 20 December 2026. Repository [minshawi0/uav-ids-difs](https://github.com/minshawi0/uav-ids-difs), branch `main`. Paper: [Drones 2026, 10, 503](https://doi.org/10.3390/drones10070503). Earlier handoffs are in the [archive](README.md).

## Where things stand

Part A is complete for one seed. Read the [conclusions](../../final-results/01-reproduction/CONCLUSIONS.md) or the illustrated [Part A report](../../final-results/01-reproduction/Part-A-Report.pdf).

| Phase | Status | Where |
|---|---|---|
| Data, preprocessing, clean CNNs (Tables 5–11) | ✅ | [Part A index](../../final-results/01-reproduction/README.md) |
| DIFS rankings, IG + FPC and LIME + FPC (Figures 9–11) | ✅ | [independent report](../../final-results/01-reproduction/independent/README.md) |
| Robustness round 1, ε = 0.1 (36 cells) | ✅ verified, kept as an earlier round | [round 1](../../final-results/01-reproduction/06-robustness/round-1-eps-0.1/README.md) |
| Robustness round 2, ε = 0.03, the paper's settings (36 cells) | ✅ verified | [round 2](../../final-results/01-reproduction/06-robustness/round-2-eps-0.03/README.md) |
| Tables 18–19 and conclusions | ✅ | [Tables 18–19](../../final-results/01-reproduction/06-robustness/tables-18-19/README.md) |
| Seeds 43 and 44 (the paper averages three) | ○ prepared, not run | see below |

## Next step, if wanted

Run seeds 43 and 44 on a Colab T4 with [`uav-ids-robustness-v3.ipynb`](../../final-results/01-reproduction/06-robustness/code/round-2/uav-ids-robustness-v3.ipynb). Set `EPS = 0.03` and `EXTRA_SEEDS = [43, 44]` in the first cell, choose **Run all**, and upload the private payload `pay3.tgz` when asked. It takes about two hours and downloads one zip of results without model files. Verify each seed with [`verify_cells.py`](../../final-results/01-reproduction/06-robustness/code/verify_cells.py), collect it with [`collect_round.py`](../../final-results/01-reproduction/06-robustness/code/collect_round.py) and report mean ± std.

## Rules

- Part A only. Parts B and C are paused.
- Keep every historical run and negative finding. Leave unmeasured fields blank. Don't force agreement with the paper.
- Publish scores, settings, per-row correctness flags and input hashes only. Checkpoints for the robustness phase, input tensors, cohorts and payloads stay private.
- No invented Table 18 checkmarks, and no claims that perturbed traffic stays functional.
- Commit validated steps to `main` under the project owner's name.

## Where the private inputs are

The three input bundles (training and test cohorts, original checkpoints, model definitions and manifests) and the DIFS top-ten lists are packed in `pay3.tgz` (SHA-256 `22f6cfca12421bfdeeeadf8a36f94fb52dffee4daca88931f0a96f14abaf625b`). Each bundle's `manifest.json` lists the hash of every file, and every published cell records the hashes it used.
