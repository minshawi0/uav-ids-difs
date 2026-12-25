# GCS code explained · Round 4

Code: [2-gcs_round4_cnn.py](2-gcs_round4_cnn.py). It is the notebook's code, unchanged.

**In one sentence:** rebuild the Round 2 split, then train the same CNN five times from scratch to see how stable it is. Trial 42a is the one we use.

## Step 1 · Load and clean (`read_inputs`, lines 248–283)

- The source is the original Figshare workbook. The smaller GitHub file has only 44 features and no De-authentication class, so it can't reproduce the paper.
- Duplicate rows are removed (line 272): 823,632 rows become 373,891. All ten class counts then match the paper's Table 6 (checked on line 292).
- **Columns are named `field_01` to `field_84`** because the workbook's headers look shifted. For example, columns A and C contain addresses. We use positions instead of trusting the names.

## Step 2 · Split and preprocess (`prepare`, lines 290–399)

- Lines 302–309 put rows with identical inputs in one group, then split the groups 70/15/15. An identical input can't be in both train and test.
- Lines 316–320 turn the two address columns into integer codes, learned from training rows. Unknown addresses become -1.
- Lines 321–323 fill missing numbers with the training median.
- Line 324 fits StandardScaler on training rows only.
- Lines 327–330 check for identical records again after scaling, and repeat the process if any cross between splits.
- Lines 342–369 move validation rows to test until every class count matches the paper's Table 11. This came from Round 2.
- The end of the function confirms the split is exactly the Round 2 split.

## Step 3 · The CNN (lines 53–76)

Each record enters as one channel with 84 values. The filters slide across the feature columns of that single record.

| Layer | Output | What it does |
|---|---:|---|
| Input | 1 × 84 | One network record |
| Conv1d 64 + ReLU + BatchNorm | 64 × 84 | 64 filters, each looking at 3 neighbouring columns |
| MaxPool | 64 × 42 | Keeps the stronger of every two values |
| Conv1d 128 + ReLU + BatchNorm | 128 × 42 | Combines the first patterns |
| MaxPool | 128 × 21 | Halves the length again |
| Conv1d 256 + ReLU + BatchNorm | 256 × 21 | More complex patterns |
| MaxPool | 256 × 10 | Halves the length again |
| Flatten | 2,560 | One long vector |
| Dense 512 + ReLU + Dropout 0.3 | 512 | Combines all patterns |
| Dense 256 + ReLU + Dropout 0.3 | 256 | Compresses them |
| Dense 10 | 10 | One score per class, highest wins |

Total: **1,569,546 trainable parameters**.

- **ReLU** turns negative values into zero, so the network can learn non-linear patterns.
- **BatchNorm** keeps values in a stable range, which helps training.
- **Dropout** switches off 30% of the neurons at random during training, to reduce overfitting. It is off during testing.
- **There is no softmax layer** because PyTorch's `CrossEntropyLoss` applies it internally.

## Step 4 · Training setup (lines 176 and 210–213)

| Line | Code | Meaning |
|---|---|---|
| 176 | `torch.manual_seed` | Fixes the random starting weights and row order |
| 210 | `bincount(y).reciprocal()` | Class weight = 1 / number of training rows |
| 211 | `CrossEntropyLoss(weight=...)` | Mistakes on rare classes cost more. One De-authentication row (925 in training) weighs 156 times more than one DoS row (144,681). |
| 212 | `Adam(lr=0.001)` | The optimizer that updates the weights |
| 213 | `ReduceLROnPlateau(patience=3)` | Divides the learning rate by 10 after more than 3 epochs without improvement |

The preset `table8` (line 37) sets 20 epochs, batch 2,048 and patience 5.

## Step 5 · Training loop (lines 216–233)

For every epoch:
1. Shuffle the training rows and cut them into batches of 2,048.
2. For each batch: clear old gradients, predict, measure the loss, backpropagate, update the weights.
3. Predict the validation set and compute the weighted validation loss.
4. If it is the lowest so far, save the model as `best.pt`.
5. If 5 epochs pass without a new best, stop early.

**In this run:** for trial 42a the lowest weighted validation loss was at epoch 8 (0.356). Five epochs passed without improvement, so it stopped at epoch 13 and used the epoch 8 weights.

The saving is done by `track` (lines 125–137). `RULES` (line 122) keeps only rule A from Round 3, the lowest weighted validation loss.

## Step 6 · Test (`compare`, lines 139–164)

Reloads the best epoch and scores it on validation and test. The epoch is fixed before any test prediction is made (lines 234–239).

## Step 7 · Five trials (new in Round 4)

- `PLAN` (line 123) lists the trials: 42a, 42b, 43, 44 and 45.
- Lines 517–525 run each one from scratch on the same data.
- `summarize` (line 401) compares 42a with 42b, and gives the mean and spread of seeds 43, 44 and 45.

**What it showed:** 42a and 42b began with identical weights but ended at 90.33% and 63.59%. The seed was fixed, but deterministic GPU mode was not turned on.

## What to remember

- The model, data and settings are the same as Round 3, rule A. **Round 4 only repeats the training.**
- So 42a is not a better algorithm. It is the best result of the same algorithm.
