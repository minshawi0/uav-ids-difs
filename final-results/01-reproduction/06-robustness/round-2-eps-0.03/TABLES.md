| Table | Scenario | Attack | Features | Model | Paper clean | Our clean | Paper robust | **Our robust** | Δ robust (pp) | White-box robust |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 12 | UAV | BIM | all inputs | Initial | 96.31 | 96.28 | 95.45 | **94.69** | 🟢 -0.76 | same |
| 12 | UAV | FGSM | all inputs | Initial | 96.34 | 96.28 | 95.50 | **94.75** | 🟢 -0.75 | same |
| 12 | UAV | BIM | all inputs | Retrained | 95.24 | 96.39 | 99.93 | **99.99** | 🟢 +0.06 | 76.42 |
| 12 | UAV | FGSM | all inputs | Retrained | 95.82 | 96.59 | 99.71 | **99.99** | 🟢 +0.28 | 83.37 |
| 13 | AP | FGSM | all inputs | Initial | 95.23 | 95.99 | 95.64 | **94.54** | 🟢 -1.10 | same |
| 13 | AP | BIM | all inputs | Initial | 96.17 | 95.99 | 94.51 | **94.32** | 🟢 -0.19 | same |
| 13 | AP | BIM | all inputs | Retrained | 95.44 | 97.17 | 99.91 | **99.97** | 🟢 +0.06 | 86.24 |
| 13 | AP | FGSM | all inputs | Retrained | 93.97 | 96.91 | 99.63 | **99.98** | 🟢 +0.35 | 88.43 |
| 14 | GCS | FGSM | all inputs | Initial | 69.54 | 90.33 | 94.88 | **91.95** | 🟡 -2.93 | same |
| 14 | GCS | BIM | all inputs | Initial | 78.93 | 90.33 | 86.32 | **91.36** | 🔴 +5.04 | same |
| 14 | GCS | BIM | all inputs | Retrained | 93.65 | 56.97 | 99.97 | **100.00** | 🟢 +0.03 | 59.84 |
| 14 | GCS | FGSM | all inputs | Retrained | 91.78 | 80.51 | 99.96 | **100.00** | 🟢 +0.04 | 43.79 |
| 15 | UAV | FGSM | IG + FPC | Initial | 96.26 | 96.28 | 96.91 | **99.88** | 🟡 +2.97 | same |
| 15 | UAV | FGSM | IG + FPC | Retrained | 91.05 | 96.53 | 99.36 | **100.00** | 🟢 +0.64 | 97.83 |
| 15 | UAV | FGSM | LIME + FPC | Initial | 96.30 | 96.28 | 95.75 | **99.89** | 🟡 +4.14 | same |
| 15 | UAV | FGSM | LIME + FPC | Retrained | 95.80 | 96.70 | 99.91 | **100.00** | 🟢 +0.09 | 97.74 |
| 15 | UAV | BIM | IG + FPC | Initial | 96.49 | 96.28 | 96.49 | **99.88** | 🟡 +3.39 | same |
| 15 | UAV | BIM | IG + FPC | Retrained | 95.65 | 96.54 | 99.93 | **100.00** | 🟢 +0.07 | 97.94 |
| 15 | UAV | BIM | LIME + FPC | Initial | 96.49 | 96.28 | 95.32 | **99.89** | 🟡 +4.57 | same |
| 15 | UAV | BIM | LIME + FPC | Retrained | 96.19 | 96.39 | 99.99 | **100.00** | 🟢 +0.01 | 97.91 |
| 16 | AP | FGSM | IG + FPC | Initial | 95.27 | 95.99 | 98.75 | **99.41** | 🟢 +0.66 | same |
| 16 | AP | FGSM | IG + FPC | Retrained | 70.69 | 95.98 | 93.14 | **100.00** | 🔴 +6.86 | 95.20 |
| 16 | AP | FGSM | LIME + FPC | Initial | 95.95 | 95.99 | 96.47 | **99.14** | 🟡 +2.67 | same |
| 16 | AP | FGSM | LIME + FPC | Retrained | 96.66 | 94.04 | 99.83 | **99.96** | 🟢 +0.13 | 97.40 |
| 16 | AP | BIM | IG + FPC | Initial | 96.02 | 95.99 | 97.46 | **99.41** | 🟢 +1.95 | same |
| 16 | AP | BIM | IG + FPC | Retrained | 95.07 | 96.57 | 99.93 | **100.00** | 🟢 +0.07 | 97.22 |
| 16 | AP | BIM | LIME + FPC | Initial | 95.91 | 95.99 | 98.47 | **99.13** | 🟢 +0.66 | same |
| 16 | AP | BIM | LIME + FPC | Retrained | 95.08 | 96.90 | 99.66 | **99.99** | 🟢 +0.33 | 96.28 |
| 17 | GCS | FGSM | IG + FPC | Initial | 66.87 | 90.33 | 99.76 | **98.67** | 🟢 -1.09 | same |
| 17 | GCS | FGSM | IG + FPC | Retrained | 93.90 | 82.25 | 99.91 | **99.94** | 🟢 +0.03 | 95.35 |
| 17 | GCS | FGSM | LIME + FPC | Initial | 64.82 | 90.33 | 97.80 | **99.40** | 🟢 +1.60 | same |
| 17 | GCS | FGSM | LIME + FPC | Retrained | 73.54 | 95.37 | 99.44 | **99.76** | 🟢 +0.32 | 62.43 |
| 17 | GCS | BIM | IG + FPC | Initial | 79.26 | 90.33 | 95.57 | **98.65** | 🟡 +3.08 | same |
| 17 | GCS | BIM | IG + FPC | Retrained | 77.52 | 56.44 | 99.97 | **100.00** | 🟢 +0.03 | 83.25 |
| 17 | GCS | BIM | LIME + FPC | Initial | 77.11 | 90.33 | 96.46 | **99.39** | 🟡 +2.93 | same |
| 17 | GCS | BIM | LIME + FPC | Retrained | 82.29 | 67.93 | 99.97 | **100.00** | 🟢 +0.03 | 95.14 |
