# AP model importance · Colab verification

**All 27 eligible features ranked in exactly the same order** as the [reference run](../results/mpi.csv). Both runs used the selected AP Round 2 checkpoint, the same 642 distinct validation examples from 11 classes and 256 integration steps. The largest difference in normalized importance was below 0.000003. Validation accuracy matched at 95.97%. This is a check of the same model and examples across two environments.

![Colab model importance](mpi.png)

The 23 excluded inputs stayed outside the ranking. The strongest eligible signals were the checksum flag, channel frequency and frame encapsulation type. The scores are relative importance values, not accuracy percentages.

LIME checked the same 11 examples in both runs. Its local fit was close to zero for DDoS, Replay and Reconnaissance. Interpret those local explanations cautiously. Reconnaissance had just two validation records.

This completes the AP model-importance check. Functional impact and the combined DIFS ranking remain open.

[Score comparison](comparison.csv) · [Colab scores](mpi.csv) · [Excluded features](excluded.csv) · [Local checks](lime.csv) · [Sample](sample.csv) · [Versions and validation](checks.json)

Source archive SHA-256 is `ae300dc149f9729732627ccb8e8241225101957d96be56202da28dabf610e57d`.
