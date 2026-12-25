# UAV code explained · Round 2

Code: [2-uav_round2_cnn.py](2-uav_round2_cnn.py). It is the notebook's code, unchanged.

**In one sentence:** rebuild the Round 1 split, move part of validation into test to reach 20%, train the CNN, keep the epoch with the lowest validation loss, and test it once.

## Step 1 · Load and clean (lines 469–487)

- Downloads the original CSV and checks its SHA-256, so everyone uses the same file.
- `canonical_label` (line 204) fixes spelling variants of the labels, such as "ewil twin" to "Evil Twin".
- `to_numeric` (line 70) converts text to numbers, including hex values such as `0x00`.
- `parse_all` (line 85) treats a column as numeric if at least 90% of its values parse as numbers. Otherwise it is categorical. Here the categorical columns are `arp.hw.type`, `ip.dst`, `ip.proto` and `ip.ttl`.
- Duplicate records (same features and same label) are removed: 860,652 labelled rows become 849,061.
- `keep_ids=True` keeps all 44 features, **including identifiers and timestamps**.

## Step 2 · Split and preprocess (lines 488–551)

- `partition` (line 452, called on line 488) makes the 70/15/15 split of Round 1, class by class.
- Lines 501–503 remove records that became identical to one in an earlier split after scaling. This leaves 847,565 rows.
- Lines 505–511 confirm the split is exactly the Round 1 split.

**New in Round 2 (lines 512–541):**
- Line 513 sets the target: 20% of all rows for testing.
- Lines 517–524 decide how many rows each class gives, always leaving at least one in validation.
- Lines 525–539 pick those rows at random (seed 42) and move them from validation to test.
- Lines 542–547 check again that no record is in two splits and all 13 classes are present.

The training rows are never touched, so Rounds 1 and 2 train on the same data.

**Preprocessing (`Preprocessor`, lines 115–169), fitted on training rows only (line 491):**
- missing number → the column's median
- missing category → the most common value
- category → an integer code (a category not seen in training becomes -1)
- every column → StandardScaler (mean 0, standard deviation 1)

Fitting on training rows only keeps validation and test information out of training.

## Step 3 · The CNN (lines 272–295)

Each record enters as one channel with 44 values. The filters slide across the feature columns of that single record.

| Layer | Output | What it does |
|---|---:|---|
| Input | 1 × 44 | One network record |
| Conv1d 64 + ReLU + BatchNorm | 64 × 44 | 64 filters, each looking at 3 neighbouring columns |
| MaxPool | 64 × 22 | Keeps the stronger of every two values |
| Conv1d 128 + ReLU + BatchNorm | 128 × 22 | Combines the first patterns |
| MaxPool | 128 × 11 | Halves the length again |
| Conv1d 256 + ReLU + BatchNorm | 256 × 11 | More complex patterns |
| MaxPool | 256 × 5 | Halves the length again |
| Flatten | 1,280 | One long vector |
| Dense 512 + ReLU + Dropout 0.3 | 512 | Combines all patterns |
| Dense 256 + ReLU + Dropout 0.3 | 256 | Compresses them |
| Dense 13 | 13 | One score per class, highest wins |

Total: **914,957 trainable parameters**.

- **ReLU** turns negative values into zero, so the network can learn non-linear patterns.
- **BatchNorm** keeps values in a stable range, which helps training.
- **Dropout** switches off 30% of the neurons at random during training, to reduce overfitting. It is off during testing.
- **There is no softmax layer** because PyTorch's `CrossEntropyLoss` applies it internally.

## Step 4 · Training setup (lines 351 and 378–381)

| Line | Code | Meaning |
|---|---|---|
| 351 | `torch.manual_seed` | Fixes the random starting weights and row order |
| 378 | `bincount(y).reciprocal()` | Class weight = 1 / number of training rows |
| 379 | `CrossEntropyLoss(weight=...)` | Mistakes on rare classes cost more. One Reconnaissance row (4 in training) weighs about 33,800 times more than one DDoS row (135,226). |
| 380 | `Adam(lr=0.001)` | The optimizer that updates the weights |
| 381 | `ReduceLROnPlateau(patience=3)` | Divides the learning rate by 10 after more than 3 epochs without improvement |

The preset `table8` (line 256) sets 20 epochs, batch 2,048 and patience 5.

## Step 5 · Training loop (lines 384–408)

For every epoch:
1. Shuffle the training rows and cut them into batches of 2,048.
2. For each batch: clear old gradients, predict, measure the loss, backpropagate, update the weights.
3. Predict the validation set and compute the weighted validation loss.
4. If it is the lowest so far, save the model as `best.pt`.
5. If 5 epochs pass without a new best, stop early.

**In this run:** the lowest validation loss was at epoch 4 (0.080). Five epochs passed without improvement, so it stopped at epoch 9 and used the epoch 4 weights.

## Step 6 · Test (lines 409–447)

Reloads `best.pt`, predicts the test rows once, and saves the per-class scores, the confusion matrix and the comparison with the paper.

## What to remember

- The model, features and settings are the same as Round 1. **Only the validation/test division changed.**
