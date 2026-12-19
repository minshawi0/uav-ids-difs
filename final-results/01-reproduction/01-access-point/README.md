# Access Point · Final clean CNN baseline

**We selected Round 2 for the main comparison.** Its test set matched the paper’s size and the number of records in each of the 11 classes. Among the runs with those counts, it came closest on both scores. We made this choice after seeing the results. The three repeats show how much the result depended on the training run.

[Presentation PDF](AP-Final-Report.pdf) · [Selected notebook](round-2/AP-Round-2.ipynb) · [Selected model](round-2/best.pt) · [All six scores](all-runs.csv) · [Replay checks](verification.txt)

![AP results across all rounds](overview.png)

## What changed in each round

1. **[Round 1](round-1/README.md)** followed the paper’s written 70/15/15 split. Its F1 score was closest to the paper’s, but we tested 31,562 fewer records. The [second run on that split](round-1/repeat/README.md) is included separately.
2. **[Round 2](round-2/README.md)** kept 70% for training, used 10% for validation and 20% for testing. We chose the 20% test share because the counts in Tables 6 and 10 support it. We made the 10% validation choice ourselves. The split changed which records were used, so differences cannot be attributed to test size alone.
3. **[Round 3](round-3/README.md)** kept the Round 2 records fixed and changed the starting weights and training order. The three runs averaged 94.13% accuracy and 89.59% macro F1. This tests repeatability on a known dataset. It does not measure generalization to new traffic.

## Why accuracy and macro F1 tell different stories

Round 2 got **121,189 of 126,248** records right. Most errors came from mistaking De-authentication traffic for DDoS. Those misclassifications explain 4,823 of 5,059 mistakes.

Macro F1 gives each attack type and normal traffic the same weight. Reconnaissance had only four cases. We caught all four, but two additional records were wrongly flagged, giving precision of 4/6 and recall of 4/4. That produces **80% F1**, compared with the paper’s reported 100%. Dividing the 20-point gap by 11 classes gives **1.82 percentage points**, roughly 77% of the 2.37-point macro F1 gap. This is an approximate contribution based on rounded published values. The two false alarms also affect the class they came from.

## What to present

> We reproduced the Access Point baseline closely in one run. We matched every published test count and came within 0.01 percentage points of the reported accuracy. Our class-balanced score was lower, and the later repeats varied. We therefore report a partial reproduction.

[Table 10 in the original paper](https://doi.org/10.3390/drones10070503) · [Class counts](round-1/AP-support.csv) · [Round 2 confusion matrix](round-2/confusion.csv) · [Repeat scores by class](round-3/class-f1.csv)

## Reproduce and review

The [selected round folder](round-2/) contains its full notebook, model, settings, exact row indices, class order, feature order, plots and metrics. The notebook rebuilds the fitted preprocessing state from the original CSV. The original serialized preprocessing state remains in the Colab ZIP outside GitHub. [Replay all six models without training](../resources/README.md).

[Round 1 graph](round-1/comparison.png) · [Round 2 graph](round-2/comparison.png) · [Round 3 graph](round-3/comparison.png)
