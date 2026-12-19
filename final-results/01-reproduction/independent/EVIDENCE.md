# Independent reproduction · Evidence map

The [paper](https://www.mdpi.com/2504-446X/10/7/503) defines the research questions. Comparable measurements with the same general methods are the objective. The stricter [historical audit](../../../docs/archive/REPRODUCTION-AUDIT.md) documents previous decisions. Its progress estimate and the author-contact step are superseded.

[Inventory of 345 existing files](inventory.csv) · [Immutable source snapshot](https://github.com/minshawi0/uav-ids-difs/tree/dabb8bcffd244dcd8d3af93a43df248b815bf6d6/final-results/01-reproduction)

Inventory paths are relative to the parent of this directory. Blob IDs preserve the exact evidence at consolidation. The folders remain in place to protect notebook links. The 18 checkpoint entries include repeated runs and two identical GCS R3 selections.

| Purpose | UAV1 | UAV2 · AP | UAV3 · GCS |
|---|---|---|---|
| Tables 5–6 · source, preparation, splits | [R2 stats](../02-uav/round-2/stats.json) | [R2 stats](../01-access-point/round-2/stats.json) | [Workbook](../03-gcs/GCS-source-check.json) and [splits](../03-gcs/round-4/stats.json) |
| Tables 7–11 · saved clean evidence | [R2](../02-uav/round-2/) | [R2](../01-access-point/round-2/) | [42a history](../03-gcs/round-4/42a/) and [weights and predictions summary](../03-gcs/round-4/42a/A/) |
| Training notebooks with preparation code | [UAV](../../../part1/UAV-Round-2.ipynb) | [AP](../../../part1/AP-Round-2.ipynb) | [GCS](../../../part1/GCS-Round-4.ipynb) |
| Prior comparisons, instability and charts | [UAV](../02-uav/) | [AP](../01-access-point/) | [GCS](../03-gcs/) |
| Existing PDF reports | [UAV](../02-uav/UAV-Final-Report.pdf) | [AP](../01-access-point/AP-Final-Report.pdf) | [GCS](../03-gcs/GCS-Final-Report.pdf) |
| Figs. 9–11 · attribution notebooks, samples, clusters, FPC and ten ranks | [UAV](../04-difs/02-uav/) | [AP](../04-difs/01-access-point/) | [GCS](../04-difs/03-gcs/) |

[Shared preprocessing](../../../scripts/preproc_lib.py) · [Archived source and verification material](../resources/) · [Colab launch links](../../../part1/README.md). Scenario notebooks take precedence over generic script defaults. Each selected checkpoint is best.pt. The class reports, confusion matrices, history and partition arrays remain alongside the run or at its parent level. Existing training notebooks are provenance links only. No need to run them.

The [missing-data archive](../05-robustness/) stays outside the research comparison. No Part B or C work is included.
