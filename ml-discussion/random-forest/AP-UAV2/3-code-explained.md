# Access Point (UAV2-IDS) · Random Forest code explained

Code: [2-ap_random_forest.py](2-ap_random_forest.py). One script handles all three devices, so the same file is in each folder. This device is selected with `--scenarios AP`.

**In one sentence:** train a forest on the CNN's data, rank its features, attack it, retrain it on the attacks, and compare it with the CNN.

## Step 1 · Load the data (`scenario`, line 154)

Loads the same frozen train, validation and test rows as the CNN: already cleaned and standardized, 50 features.

## Step 2 · Train the forest (`fit`, line 56)

| Setting | Value | Meaning |
|---|---|---|
| `n_estimators` | 100 | 100 decision trees vote on each record |
| `min_samples_leaf` | 2 | Every final leaf holds at least 2 rows, which limits memorising |
| `max_samples` | 0.5 | Each tree sees a random half of the data, so trees differ |
| `class_weight` | `balanced_subsample` | Rare classes count more, based on the rows each tree sees |
| `random_state` | 42 | Makes the run repeatable |

Two forests are trained, with and without class weights (from line 176). The one with the better **validation** macro F1 is kept, then scored on the test set. **The saved settings show the weighted forest was used here.**

**How a forest decides:** each tree asks a series of yes/no questions, such as "is `frame.len` above this value?". Each tree gives class probabilities, the forest averages them, and the highest wins. There are no epochs, learning rate or backpropagation.

## Step 3 · DIFS feature ranking (`difs`, line 99)

Each feature gets a score made of two equal halves (line 125):
- **Importance (MPI):** how much it affects the prediction, from SHAP or LIME.
- **FPC (`fpc_scores`, line 71):** how much macro F1 drops when the feature is replaced by its cluster centre.

The ten best are kept. Identifier and clock columns are excluded **from this ranking only**. The forest itself still uses them.

The CNN used Integrated Gradients. A forest has no gradients, so SHAP takes its place.

**Why FPC is mostly zero:** the forest has many trees and overlapping features, so replacing one feature rarely changes its answer. When FPC is zero, the rank comes only from SHAP or LIME.

## Step 4 · Attack and retrain (from line 201)

For FGSM and BIM, on all features and on each top-ten list:
1. Build the attacked test and training rows on the **original CNN**.
2. Train a new forest on clean plus attacked training rows, twice the data.
3. Score the original and the retrained forest on clean and attacked test rows.

There are 5 feature lists × 2 attacks = 10 retrained forests.

## Step 5 · Direct attack (`direct_robust`, line 134)

Takes up to 1,000 correct rows and tries 100 random changes of ±0.03 on each. A row counts as robust if none of them fools the forest. This is a weak attack, so the real robustness could be lower.

## Step 6 · Compare (`compare`, line 229)

Writes the forest and CNN scores side by side to CSV files.
