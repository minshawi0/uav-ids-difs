#!/usr/bin/env bash
# Set EPOCHS=25 for longer runs. Uses the active Python environment.
set -euo pipefail
cd "$(dirname "$0")/.."
epochs="${EPOCHS:-1}"
mkdir -p reports
python -m unittest discover -s tests -v
python scripts/audit_columns.py uav ap gcs | tee reports/column_audit.txt
python scripts/preprocess.py uav ap
python scripts/check_splits.py uav ap
python scripts/train_cnn.py uav ap uav/blocks ap/blocks --epochs "$epochs"
python scripts/difs.py uav ap uav/blocks ap/blocks
for seed in 43 44; do
    python scripts/preprocess.py uav ap --seed "$seed"
    python scripts/check_splits.py "uav/seed-$seed" "ap/seed-$seed"
    python scripts/train_cnn.py "uav/seed-$seed" "ap/seed-$seed" --epochs "$epochs"
done
python scripts/preprocess.py uav ap --keep-ids
python scripts/check_splits.py uav/keep-ids ap/keep-ids
python scripts/train_cnn.py uav/keep-ids ap/keep-ids --epochs "$epochs"
python scripts/report.py
