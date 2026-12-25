# Access Point code explained · Round 2

Code: [2-ap_round2_cnn.py](2-ap_round2_cnn.py). It is the notebook's code, unchanged.

**In one sentence:** download the AP data, clean it, split it 70/10/20, train the CNN, keep the epoch with the lowest validation loss, and test it once.

## Step 1 · Load and clean (lines 455–473)

- Downloads the original CSV and checks its SHA-256, so everyone uses the same file.
- `canonical_label` (line 204) fixes spelling variants of the labels, such as "ewil twin" to "Evil Twin".
- `to_numeric` (line 70) converts text to numbers, including hex values such as `0x00`.
- `parse_all` (line 85) treats a column as numeric if at least 90% of its values parse as numbers. Otherwise it is categorical. Here the categorical columns are `wlan.seq`, `ip.proto` and `ip.ttl`.
- Duplicate records (same features and same label) are removed: 631,356 labelled rows become 631,239.
- `keep_ids=True` keeps all 50 features, **including identifiers and timestamps**.

## Step 2 · Split and preprocess (lines 474–499)

**This is the part that changed from Round 1.**
- Line 474 takes 20% for the test set first. It is stratified, so each class keeps its share.
- Line 475 takes 63,124 of the remaining rows for validation (10% of the total).
- Lines 477–479 stop the program unless all 11 class counts equal the paper's Table 10.
- Lines 492–494 stop the program if an identical record appears in two splits.

**Preprocessing (`Preprocessor`, lines 115–169), fitted on training rows only (line 482):**
- missing number → the column's median
- missing category → the most common value
- category → an integer code (a category not seen in training becomes -1)
- every column → StandardScaler (mean 0, standard deviation 1)

Fitting on training rows only keeps validation and test information out of training.

## Step 3 · The CNN (lines 272–295)

Each record enters as one channel with 50 values. The filters slide across the feature columns of that single record.

| Layer | Output | What it does |
|---|---:|---|
| Input | 1 × 50 | One network record |
| Conv1d 64 + ReLU + BatchNorm | 64 × 50 | 64 filters, each looking at 3 neighbouring columns |
| MaxPool | 64 × 25 | Keeps the stronger of every two values |
| Conv1d 128 + ReLU + BatchNorm | 128 × 25 | Combines the first patterns |
| MaxPool | 128 × 12 | Halves the length again |
| Conv1d 256 + ReLU + BatchNorm | 256 × 12 | More complex patterns |
| MaxPool | 256 × 6 | Halves the length again |
| Flatten | 1,536 | One long vector |
| Dense 512 + ReLU + Dropout 0.3 | 512 | Combines all patterns |
| Dense 256 + ReLU + Dropout 0.3 | 256 | Compresses them |
| Dense 11 | 11 | One score per class, highest wins |

Total: **1,045,515 trainable parameters**.

- **ReLU** turns negative values into zero, so the network can learn non-linear patterns.
- **BatchNorm** keeps values in a stable range, which helps training.
- **Dropout** switches off 30% of the neurons at random during training, to reduce overfitting. It is off during testing.
- **There is no softmax layer** because PyTorch's `CrossEntropyLoss` applies it internally.

## Step 4 · Training setup (lines 351 and 378–381)

| Line | Code | Meaning |
|---|---|---|
| 351 | `torch.manual_seed` | Fixes the random starting weights and row order |
| 378 | `bincount(y).reciprocal()` | Class weight = 1 / number of training rows |
| 379 | `CrossEntropyLoss(weight=...)` | Mistakes on rare classes cost more. One Reconnaissance row (14 in training) weighs about 8,600 times more than one Brute-Force row (120,756). |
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

**In this run:** the lowest validation loss was at epoch 1 (0.053). Five epochs passed without improvement, so it stopped at epoch 6 and used the epoch 1 weights.

## Step 6 · Test (lines 409–447)

Reloads `best.pt`, predicts the test rows once, and saves the per-class scores, the confusion matrix and the comparison with the paper.

## What to remember

- The model and settings are the same as Round 1. **Only the split changed.**
- Round 3 uses this code with training seeds 43, 44 and 45.
