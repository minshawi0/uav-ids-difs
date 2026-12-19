# Inside the UAV-NIDD CNN

**Five main hidden layers and one output layer.** Three convolutions learn local patterns, two dense layers combine them, and the final dense layer scores the classes. The input is data. PyTorch lists **20 operations** because it also lists normalization, activation, pooling, flattening and dropout. Nine operations have trainable parameters when you include the three batch normalization layers.

[Model definition](../part1/baseline.py#L46-L69) · [Input checks](../part1/baseline.py#L72-L106) · [Training and evaluation](../part1/baseline.py#L150-L190) · [Colab notebook](../../01-access-point/round-1/Part1.ipynb)

## Follow one Access Point record

The AP `keep-ids` run reads **50 numeric values from one processed row** in the order saved in `feature_names.json`. These include encoded fields. The separate integer label tells the loss function the correct class. The CNN never sees the answer as an input. The filter slides across columns within that record. It never slides from one packet to the next.

```mermaid
flowchart TD
    A["One row with 50 features"] --> B["Three convolution blocks"]
    B --> C["Flatten to 1,536 values"]
    C --> D["512 then 256 hidden neurons"]
    D --> E["11 class scores"]
    E --> F["Highest score gives prediction"]
    E --> G["Training loss"]
    H["Known label"] --> G
    G --> I["Backpropagation and Adam"]
    I --> J["Updated weights for next batch"]
```

The UAV model uses the same design with 44 inputs, 1,280 flattened values and 13 outputs. It trains separately. Table 8 refers to the paper’s training settings. It does not count layers.

## Every operation in execution order

The index matches `net[index]`. Shapes omit the batch dimension. Before flattening, read each shape as channels × positions. A full AP training batch starts at `[2048, 1, 50]`.

| Index | PyTorch operation | AP output | What happens |
|---:|---|---:|---|
| 0 | **Conv1d** | 64 × 50 | Each of 64 filters scores a sliding window of three input values. |
| 1 | ReLU | 64 × 50 | Replace negative scores with zero. |
| 2 | BatchNorm1d | 64 × 50 | Normalize each channel and learn its scale and offset. |
| 3 | MaxPool1d | 64 × 25 | Keep the larger value in each adjacent pair per channel. |
| 4 | **Conv1d** | 128 × 25 | Each new filter combines three positions across all 64 channels. |
| 5 | ReLU | 128 × 25 | Clip negative responses to zero. |
| 6 | BatchNorm1d | 128 × 25 | Normalize the 128 channels independently. |
| 7 | MaxPool1d | 128 × 12 | Keep pairwise maxima. The unpaired last position drops out. |
| 8 | **Conv1d** | 256 × 12 | Combine three positions across 128 channels into 256 responses per position. |
| 9 | ReLU | 256 × 12 | Clip negative responses to zero. |
| 10 | BatchNorm1d | 256 × 12 | Normalize the 256 channels independently. |
| 11 | MaxPool1d | 256 × 6 | Reduce 12 positions to six. |
| 12 | Flatten | 1,536 | Lay out all 256 × 6 values in a single vector. |
| 13 | **Linear** | 512 | Each neuron combines all 1,536 values with its own weights and bias. |
| 14 | ReLU | 512 | Keep positive responses. |
| 15 | Dropout | 512 | During training, randomly zero each activation with probability 0.30 and rescale survivors. |
| 16 | **Linear** | 256 | Combine the 512 responses into 256 learned signals. |
| 17 | ReLU | 256 | Keep positive responses. |
| 18 | Dropout | 256 | Apply the same training-only rule to this layer. |
| 19 | **Linear** | 11 | Produce one raw score per class. The highest score wins. |

The AP model has **1,045,515 trainable parameters**. The first dense layer alone has 1,536 × 512 weights plus 512 biases. During evaluation dropout switches off and batch normalization uses stored running statistics.

## What does a filter recognize?

For an illustrative window of three values, one filter computes a weighted sum plus a bias. With zero bias, the same filter gives different responses as it moves.

| Input window | Filter weights | Response before ReLU |
|---|---|---:|
| 0.9, 0.7, 0.2 | 0.8, 0.6, −0.5 | 1.04 |
| 0.7, 0.2, 0.8 | 0.8, 0.6, −0.5 | 0.28 |

The last value suppresses this filter’s response. The network learns these weights from classification errors. Like combining strokes into a letter, deeper layers can combine simpler signals. Here, column order determines which signals are neighbors. An individual filter’s meaning requires measurement.

## See the actual input and all 20 outputs in Colab

After notebook section 4, run this optional cell. It reads one real AP training row and prints every feature name, value and layer shape. The temporary model has random weights, so use it for shapes only. The cell preserves the CPU random state.

```python
p = root / "ap" / "keep-ids"
names = read(p / "feature_names.json")
classes = read(p / "label_classes.json")
row = pd.read_parquet(p / "train.parquet").iloc[0]
print(row[names].to_string())
print("True class", classes[int(row["label"])])
z = torch.tensor(row[names].to_numpy(dtype="float32")).reshape(1, 1, -1)

with torch.random.fork_rng(devices=[]), torch.no_grad():
    demo = model(len(names), len(classes)).eval()
    print("Parameters", sum(v.numel() for v in demo.parameters()))
    print("Input", tuple(z.shape))
    for i, layer in enumerate(demo):
        z = layer(z)
        print(i, layer, tuple(z.shape))
```

For learned scores after section 5 of the matching AP run, use this separate cell. It uses the saved checkpoint and the same row.

```python
demo.load_state_dict(torch.load(out / "best.pt", map_location="cpu", weights_only=True))
demo.eval()
with torch.no_grad():
    x_one = torch.tensor(row[names].to_numpy(dtype="float32")).reshape(1, 1, -1)
    scores = demo(x_one)[0]
print(pd.Series(scores.numpy(), index=classes).sort_values(ascending=False))
print("Prediction", classes[scores.argmax().item()])
```

This training row illustrates the calculation. Evaluate performance on held-out data.

## Where the weights change

The model starts with random weights. For each batch, the [training loop](../part1/baseline.py#L151-L184) clears gradients, computes class-weighted cross-entropy, calls `backward()` to calculate gradients and calls `opt.step()` to update parameters. Inverse class counts give rare classes more influence. Validation loss selects `best.pt`. The trainer reloads it before computing test predictions. See `test.json` for overall metrics, `classes.csv` for individual classes and `confusion.csv` for misclassifications.

## Where feature selection changes the workflow

```mermaid
flowchart TD
    A["Fixed data partitions"] --> B["Train baseline on all candidate columns"]
    B --> C["Rank features using training and validation data"]
    C --> D["Choose columns and preserve their order"]
    D --> E["Apply same columns to every split"]
    E --> F["Train a fresh CNN with the new width"]
    F --> G["Compare validation performance"]
    G --> H["Lock settings and evaluate on held-out test data"]
```

The [Part 1 trainer](../part1/baseline.py#L115-L153) uses every column in the chosen profile. The separate [DIFS script](../scripts/difs.py) expects its own matching `cnn.pt` and `metrics.json`. It combines two normalized measures equally, the average magnitude of Integrated Gradients and the change in validation macro F1 when one column is replaced with cluster-center values where available. It saves a ranking in `difs.json`. A top-ten list alone leaves the trained CNN unchanged. The Colab trainer does not automatically consume this ranking.

**For a reduced-input experiment**, apply the selection after verification and before building the model. This example assumes a ranking from the matching feature set and a preselected count of ten. Keep the baseline intact and record the chosen names in the new run’s settings.

```python
chosen = set(ranking["top10"])
idx = [i for i, name in enumerate(names) if name in chosen]
assert len(idx) == len(chosen) == 10
names = [names[i] for i in idx]
x, vx, tx = (a[:, :, idx] for a in (x, vx, tx))
# The existing model(len(names), len(classes)) now builds a 10-input CNN.
```

| AP configuration | Width after three pools | Flattened values | First dense parameters |
|---|---:|---:|---:|
| All 50 columns | 6 | 1,536 | 786,944 |
| Example with 10 columns | 1 | 256 | 131,584 |

With ten columns the first dense layer loses 655,360 parameters. The 11 output classes stay the same. Fewer than eight columns would break the current three pooling stages. Removing columns also changes which features sit beside each other, so even a highly ranked subset can perform worse.

**How to judge an improvement.** Compare the full baseline, DIFS and another selector on identical rows, seeds and training settings. Compare selectors at the same feature count. Select settings by validation macro F1, track class recall and measure runtime. Check for cross-split duplicates introduced by projection. If selection uses validation labels, use an inner split for ranking to keep the comparison independent. Reserve an untouched test set for final confirmation. The AP test split has only three Reconnaissance examples, so one prediction moves that class’s recall by 33.3 percentage points. Report support alongside scores.
