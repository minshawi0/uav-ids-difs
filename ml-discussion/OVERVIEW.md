# Machine learning discussion · overview

**Start here.** This page shows who talks first, what each person covers, and where to find everything.

> [!NOTE]
> **The project in two sentences:** we detect attacks on drone networks with two models, a CNN and Random Forest, on three devices. We then find the most important features (DIFS), attack both models, retrain them, and compare.

## Speaking order

| Turn | Speaker | Topic | What to say | Code to explain | Time | Report sections |
|---:|---|---|---|---|---|---|
| 1 | **Mohamed** | Opening, dataset and preprocessing | [What to say](team/1-mohamed/1-what-to-say.md) | [Code](team/1-mohamed/2-code.py) | 0:00–3:00 | 4.1, 4.2.1, 4.2.2 |
| 2 | **Omar** | How the CNN works, and the CNN on UAV | [What to say](team/2-omar/1-what-to-say.md) | [Code](team/2-omar/2-code.py) | 3:00–6:00 | 4.2.3, 4.2.4 |
| 3 | **Esmail** | The CNN on Access Point and GCS | [What to say](team/3-esmail/1-what-to-say.md) | [Code](team/3-esmail/2-code.py) | 6:00–9:00 | 4.3.1 (CNN rows) |
| 4 | **Youssef** | How Random Forest works, and the forest on Access Point | [What to say](team/4-youssef/1-what-to-say.md) | [Code](team/4-youssef/2-code.py) | 9:00–12:00 | 4.2.5, 4.2.6 |
| 5 | **Mariam** | The forest on UAV and GCS | [What to say](team/5-mariam/1-what-to-say.md) | [Code](team/5-mariam/2-code.py) | 12:00–15:00 | 4.3.1 (RF rows) |
| 6 | **Habiba** | DIFS: feature selection for both models | [What to say](team/6-habiba/1-what-to-say.md) | [Code](team/6-habiba/2-code.py) | 15:00–18:00 | 4.3.2, 4.3.3 |
| 7 | **Farah** | Attacks, retraining and the final comparison | [What to say](team/7-farah/1-what-to-say.md) | [Code](team/7-farah/2-code.py) | 18:00–21:00 | 4.3.4, 4.3.5, 4.3.6 |

**Total: 21 minutes, 3 minutes each.** Each person has a folder in [team](team/) with two files: what to say, and the code they explain.

```mermaid
flowchart LR
    M["1 Mohamed<br/>Data and<br/>preprocessing"] --> O["2 Omar<br/>How the CNN works<br/>CNN: UAV"]
    O --> E["3 Esmail<br/>CNN: AP<br/>and GCS"]
    E --> Y["4 Youssef<br/>How the forest works<br/>Forest: AP"]
    Y --> A["5 Mariam<br/>Forest: UAV<br/>and GCS"]
    A --> H["6 Habiba<br/>DIFS for<br/>both models"]
    H --> F["7 Farah<br/>Attacks and<br/>final comparison"]
    style M fill:#eeeeee,stroke:#898781,color:#0b0b0b
    style O fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style E fill:#dbe7ff,stroke:#2a78d6,color:#0b0b0b
    style Y fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
    style A fill:#ffe0d3,stroke:#eb6834,color:#0b0b0b
    style H fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
    style F fill:#d7f2e8,stroke:#1a9e77,color:#0b0b0b
```

**The report follows the same order.** Sections 1 to 3 (introduction, market survey, research survey) come before this part.

## All results on one page

![Clean scores](figures/clean-scores.png)

| | UAV | Access Point | GCS |
|---|---:|---:|---:|
| CNN accuracy / macro F1 | 96.28 / 85.97 | 95.99 / 94.63 | 90.33 / 67.36 |
| Forest accuracy / macro F1 | **100.00 / 92.31** ⚠️ | **97.45 / 97.53** | **96.82 / 78.30** |
| All features attacked (FGSM): CNN | **94.75** | **94.54** | 91.95 |
| All features attacked (FGSM): forest | 60.76 | 89.47 | 95.01 ⚠️ |

⚠️ The UAV forest falls to 95.86 / 78.76 without identifier and clock columns. The GCS attack numbers can't be ranked, because the forest faced an easier test.

## Six answers everyone must know

The professor can ask anyone.

1. **Why two scores?** Accuracy follows the big classes. Macro F1 gives every class the same weight, so it shows failures on rare attacks.
2. **Which model is better?** The forest on clean data. The CNN on UAV and AP when all features are attacked.
3. **Why does the UAV forest get 100%?** Time and identifier columns help it. Without them it gets 95.86%.
4. **How were the rounds chosen?** UAV and AP: the round whose test set best matches the paper. GCS: the best of the repeated runs.
5. **What is DIFS?** A ranking of features by two scores: importance, and how much the model gets worse without the feature's detail.
6. **What is the biggest weakness?** On GCS the forest catches 0 of 264 De-authentication attacks, and the CNN changes a lot between runs.

## Words you will hear

| Word | Meaning |
|---|---|
| Epoch | One pass over all training rows |
| Loss | How wrong the model is. Lower is better |
| Precision | Of the alarms for a class, how many were right |
| Recall | Of the real rows of a class, how many were found |
| F1 | One number that combines precision and recall |
| Seed | A number that fixes the random choices |
| Copied attack | Built on the CNN, then given to the forest |
| Direct attack | Built against the model that is being tested |

## All the pages

| Topic | CNN | Random Forest |
|---|---|---|
| Overview | [CNN](cnn/README.md) | [Random Forest](random-forest/README.md) |
| UAV | [Round and why](cnn/UAV-UAV1/1-round-and-why.md) · [Code](cnn/UAV-UAV1/2-uav_round2_cnn.py) · [Explained](cnn/UAV-UAV1/3-code-explained.md) | [Results and why](random-forest/UAV-UAV1/1-round-and-why.md) · [Code](random-forest/UAV-UAV1/2-uav_random_forest.py) · [Explained](random-forest/UAV-UAV1/3-code-explained.md) |
| Access Point | [Round and why](cnn/AP-UAV2/1-round-and-why.md) · [Code](cnn/AP-UAV2/2-ap_round2_cnn.py) · [Explained](cnn/AP-UAV2/3-code-explained.md) | [Results and why](random-forest/AP-UAV2/1-round-and-why.md) · [Code](random-forest/AP-UAV2/2-ap_random_forest.py) · [Explained](random-forest/AP-UAV2/3-code-explained.md) |
| GCS | [Round and why](cnn/GCS-UAV3/1-round-and-why.md) · [Code](cnn/GCS-UAV3/2-gcs_round4_cnn.py) · [Explained](cnn/GCS-UAV3/3-code-explained.md) | [Results and why](random-forest/GCS-UAV3/1-round-and-why.md) · [Code](random-forest/GCS-UAV3/2-gcs_random_forest.py) · [Explained](random-forest/GCS-UAV3/3-code-explained.md) |

**Both models together:** [Dataset and preprocessing](preprocessing/README.md) · [DIFS](difs/README.md) · [Attacks and final comparison](attacks/README.md)
