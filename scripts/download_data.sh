#!/usr/bin/env bash
# Downloads the three UAV-NIDD CSV archives and unpacks each into its own folder under data/extracted/.
# Source: https://github.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset (data also on figshare 10.6084/m9.figshare.25486462)
set -euo pipefail
cd "$(dirname "$0")/.."
B="https://raw.githubusercontent.com/CyberSaR-KAUST/UAV-Intrusion-Detection-Dataset/main"
mkdir -p data/raw data/extracted/uav data/extracted/ap data/extracted/gcs
curl -fsSL -o "data/raw/UAV-Case1-Label.zip"          "$B/UAV-Case1-Label.zip"
curl -fsSL -o "data/raw/Access Point Case2 Label.zip" "$B/Access%20Point%20Case2%20Label.zip"
curl -fsSL -o "data/raw/GCS-Case 3.zip"               "$B/GCS-Case%203.zip"
unzip -q -o "data/raw/UAV-Case1-Label.zip"          -d data/extracted/uav
unzip -q -o "data/raw/Access Point Case2 Label.zip" -d data/extracted/ap
unzip -q -o "data/raw/GCS-Case 3.zip"               -d data/extracted/gcs
echo "done"; du -sh data/extracted/*
