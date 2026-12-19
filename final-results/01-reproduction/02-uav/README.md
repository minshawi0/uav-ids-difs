# UAV · UAV1

**Dedicated reproduction rounds are pending.** The source CSV contains 44 inputs plus the label. Removing corrupted rows and testing deduplication variants explained the DoS discrepancy. The default reduced-feature variant yields 3,213 DoS records and 6,350 Normal records. The paper reports 7,923 Normal records. The profile retaining identifiers produces different counts.

[Audit](../resources/reports/column_audit.txt) · [Preliminary counts and one-epoch checks](../resources/reports/preprocessing_report.md) · [Paper, Tables 6 and 9](https://doi.org/10.3390/drones10070503)

Record each future round with its split, notebook, model, class scores, confusion matrix and chart. Select the primary comparison only after documenting the dataset differences.