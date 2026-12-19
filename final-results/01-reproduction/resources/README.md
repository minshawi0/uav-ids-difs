# Evidence and reproduction guide

[Source dataset](https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset) · [Paper](https://doi.org/10.3390/drones10070503) · [CNN architecture](docs/CNN-EXPLAINED.md)

## Verify the saved results without training

From this resources directory, use Python 3.12 in a fresh environment. The source download uses curl and unzip. The verifier reads the AP CSV, reconstructs the fitted transforms and loads saved weights for evaluation only.

```bash
python -m pip install -r requirements.txt
bash scripts/download_data.sh
python ../01-access-point/verify_results.py
```

If you already have the raw AP CSV, skip the download and pass its path with `--csv`. The verifier checks the original CSV hash, all model hashes, split indices for Rounds 2 and 3, prediction counts and class metrics. See the [verified output](../01-access-point/verification.txt). Different libraries or hardware can change numerical results. Use [recorded settings](../01-access-point/round-2/settings.json) for the original GPU versions.

## Rebuild the selected run

Open [AP-Round-2.ipynb](../01-access-point/round-2/AP-Round-2.ipynb) in Colab. Sections 1–3 rebuild the data and fit the preprocessing state, section 4 trains a new model and section 5 saves the results. New training can produce different scores. Keep the recorded checkpoints intact.

For the original 15% holdout, the historical notebook expects the team's original ZIP. To recreate the AP inputs directly from source after downloading the CSV, run `python scripts/preprocess.py ap --keep-ids` here. Then use `python part1/baseline.py --scenario ap --profile keep-ids --preset table8 --out runs/new-ap` only if training a new model is intended.

The [preprocessing report](reports/preprocessing_report.md), [column audit](reports/column_audit.txt), [test log](reports/verification.txt) and [class scores](reports/class_metrics.csv) document preliminary checks. They include one-epoch trials and reduced-feature experiments. The selected baseline is the [separate Round 2 run](../01-access-point/round-2/README.md). The standalone preprocessing workflow has different training defaults.

The AP CSV contains 50 inputs and one label. Some headers do not match the observed values. The identifier-retaining configuration keeps those positions for comparison. Interpretation of individual fields requires further confirmation.
