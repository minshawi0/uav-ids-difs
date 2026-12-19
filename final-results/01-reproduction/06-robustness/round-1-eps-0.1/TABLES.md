| Table | Scenario | Attack | Features | Model | Paper clean | Our clean | Paper robust | **Our robust** | Δ robust (pp) | White-box robust |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 12 | UAV | BIM | all inputs | Initial | 96.31 | 96.28 | 95.45 | **67.23** | 🔴 -28.22 | same |
| 12 | UAV | FGSM | all inputs | Initial | 96.34 | 96.28 | 95.50 | **81.88** | 🔴 -13.62 | same |
| 12 | UAV | BIM | all inputs | Retrained | 95.24 | 95.78 | 99.93 | **100.00** | 🟢 +0.07 | 44.25 |
| 12 | UAV | FGSM | all inputs | Retrained | 95.82 | 96.36 | 99.71 | **99.98** | 🟢 +0.27 | 46.35 |
| 13 | AP | FGSM | all inputs | Initial | 95.23 | 95.99 | 95.64 | **63.83** | 🔴 -31.81 | same |
| 13 | AP | BIM | all inputs | Initial | 96.17 | 95.99 | 94.51 | **55.71** | 🔴 -38.80 | same |
| 13 | AP | BIM | all inputs | Retrained | 95.44 | 96.07 | 99.91 | **99.96** | 🟢 +0.05 | 43.34 |
| 13 | AP | FGSM | all inputs | Retrained | 93.97 | 96.10 | 99.63 | **99.95** | 🟢 +0.32 | 45.50 |
| 14 | GCS | FGSM | all inputs | Initial | 69.54 | 90.33 | 94.88 | **70.51** | 🔴 -24.37 | same |
| 14 | GCS | BIM | all inputs | Initial | 78.93 | 90.33 | 86.32 | **56.61** | 🔴 -29.71 | same |
| 14 | GCS | BIM | all inputs | Retrained | 93.65 | 74.90 | 99.97 | **** | ⚪  | 33.13 |
| 14 | GCS | FGSM | all inputs | Retrained | 91.78 | 69.27 | 99.96 | **** | ⚪  | 51.63 |
| 15 | UAV | FGSM | IG + FPC | Initial | 96.26 | 96.28 | 96.91 | **99.64** | 🟡 +2.73 | same |
| 15 | UAV | FGSM | IG + FPC | Retrained | 91.05 | 96.66 | 99.36 | **100.00** | 🟢 +0.64 | 96.91 |
| 15 | UAV | FGSM | LIME + FPC | Initial | 96.30 | 96.28 | 95.75 | **99.68** | 🟡 +3.93 | same |
| 15 | UAV | FGSM | LIME + FPC | Retrained | 95.80 | 96.71 | 99.91 | **100.00** | 🟢 +0.09 | 96.75 |
| 15 | UAV | BIM | IG + FPC | Initial | 96.49 | 96.28 | 96.49 | **99.63** | 🟡 +3.14 | same |
| 15 | UAV | BIM | IG + FPC | Retrained | 95.65 | 96.55 | 99.93 | **100.00** | 🟢 +0.07 | 96.49 |
| 15 | UAV | BIM | LIME + FPC | Initial | 96.49 | 96.28 | 95.32 | **99.67** | 🟡 +4.35 | same |
| 15 | UAV | BIM | LIME + FPC | Retrained | 96.19 | 96.68 | 99.99 | **100.00** | 🟢 +0.01 | 96.60 |
| 16 | AP | FGSM | IG + FPC | Initial | 95.27 | 95.99 | 98.75 | **97.83** | 🟢 -0.92 | same |
| 16 | AP | FGSM | IG + FPC | Retrained | 70.69 | 96.91 | 93.14 | **99.98** | 🔴 +6.84 | 95.08 |
| 16 | AP | FGSM | LIME + FPC | Initial | 95.95 | 95.99 | 96.47 | **97.29** | 🟢 +0.82 | same |
| 16 | AP | FGSM | LIME + FPC | Retrained | 96.66 | 96.54 | 99.83 | **99.97** | 🟢 +0.14 | 92.83 |
| 16 | AP | BIM | IG + FPC | Initial | 96.02 | 95.99 | 97.46 | **97.79** | 🟢 +0.33 | same |
| 16 | AP | BIM | IG + FPC | Retrained | 95.07 | 95.41 | 99.93 | **99.95** | 🟢 +0.02 | 94.50 |
| 16 | AP | BIM | LIME + FPC | Initial | 95.91 | 95.99 | 98.47 | **97.20** | 🟢 -1.27 | same |
| 16 | AP | BIM | LIME + FPC | Retrained | 95.08 | 95.72 | 99.66 | **99.91** | 🟢 +0.25 | 93.60 |
| 17 | GCS | FGSM | IG + FPC | Initial | 66.87 | 90.33 | 99.76 | **96.18** | 🟡 -3.58 | same |
| 17 | GCS | FGSM | IG + FPC | Retrained | 93.90 | 85.03 | 99.91 | **99.99** | 🟢 +0.08 | 95.43 |
| 17 | GCS | FGSM | LIME + FPC | Initial | 64.82 | 90.33 | 97.80 | **99.12** | 🟢 +1.32 | same |
| 17 | GCS | FGSM | LIME + FPC | Retrained | 73.54 | 86.01 | 99.44 | **99.94** | 🟢 +0.50 | 81.49 |
| 17 | GCS | BIM | IG + FPC | Initial | 79.26 | 90.33 | 95.57 | **96.09** | 🟢 +0.52 | same |
| 17 | GCS | BIM | IG + FPC | Retrained | 77.52 | 93.75 | 99.97 | **100.00** | 🟢 +0.03 | 70.23 |
| 17 | GCS | BIM | LIME + FPC | Initial | 77.11 | 90.33 | 96.46 | **99.03** | 🟡 +2.57 | same |
| 17 | GCS | BIM | LIME + FPC | Retrained | 82.29 | 86.66 | 99.97 | **99.93** | 🟢 -0.04 | 54.82 |
