# Part A · Reproduction roadmap

[Audit and class-level differences](REPRODUCTION-AUDIT.md) · [Original study](https://www.mdpi.com/2504-446X/10/7/503) · [Cited code](https://github.com/saleemsar/UAV-ADV/tree/14c772eb488e362e17ce200f5aa26a88c4067649)

**First action only.** Request the exact release used to produce Tables 6 and 9–17 and Figures 8–11 from the corresponding author. The [public tree](https://github.com/saleemsar/UAV-ADV/tree/14c772eb488e362e17ce200f5aa26a88c4067649) lacks the cleaned inputs referenced by its notebook. No message has been sent. Freeze the [audited evidence](https://github.com/minshawi0/uav-ids-difs/tree/c178d94f0a3c5290e6a422af0f30a8ccf9edcfd4) in the meantime.

### Suggested request

> We are reproducing your Drones 2026 study. Could you share the versioned experiment files or a read-only archive used for the published tables and figures? We particularly need the cleaned three-scenario files or their hashes and preparation log, ordered predictor names including GCS, per-seed row assignments, exact training settings and selected checkpoints, per-epoch histories, both sets of attribution and ranking exports, and paired evaluation counts and run identifiers for Tables 12–17. Could you identify which split, patience and epoch settings governed each reported result, and the criteria behind Tables 18–19? Aggregate files and non-sensitive manifests would also help if raw records cannot be shared.

## Order and acceptance criteria

| Priority | Work package | Reuse and required evidence | Exit condition | Person-hours |
|---|---|---|---|---:|
| P0 | A · Data and protocol | Compare author release with Table 5 predictor conventions, Table 6 counts, hashes, preprocessing order, categorical fields, scaling and row arrays. Resolve GCS headers and UAV counts. | Signed-off per-scenario mapping of source, feature order, splits, seeds and unresolved items. No matching by forced counts. | 4–8 |
| P0 | B · Clean CNN | Compare existing weights, histories and reports to the confirmed protocol. Resolve Fig. 5 layer order, Table 8 vs narrative settings and three-seed aggregation. | Tables 7–11 clean portions and Fig. 5 verified by case. Fig. 8 supported by actual epoch data or visibly marked unavailable. | 6–12 |
| P1 | C · DIFS | Reuse verified arithmetic. Check Table 3 criteria, Table 4 illustration, Algorithm 1 and Eqs. 6–8 against original sampling, feature universe, global LIME convention and evaluation population. | Two attributable ten-row lists per case, or a documented gap for each missing list. Figures 9–11 trace to score files. | 8–16 |
| P1 | D · All-feature evidence | Reconcile the authors’ paired evaluation records for Tables 12–14 with local checkpoint IDs and Table 7 denominators. | Twelve rows accounted for, each with provenance, initially correct count, changed count, clean and conditional metrics. Unsupported rows stay missing. | 12–24 |
| P1 | E · Constrained and retrained evidence | Reconcile Tables 15–17 with both attribution branches, initial and hardened checkpoint records, split lineage and reported validity checks. | Twenty-four rows accounted for. Check same-case pairing and distinguish transparent reference-only values from local reproduction. | 10–18 |
| P2 | F · Publication package | Resolve narrative conflicts, reconcile Tables 18–19 and prepare the visual register below. Verify all summary links and numbers. | Every exhibit carries a source, status, units and limitations. The default path excludes supplementary work. | 6–12 |

**Estimate.** 46–90 person-hours, roughly 6–12 eight-hour working days for one person, conditional on access to adequate records. This covers evidence reconciliation and assembling the package. It excludes author response time, unavailable measurements, and any newly required compute or training. There is no defensible fixed deadline for exact reproduction until A is resolved. A documented missing result closes an audit item only. It earns no experimental credit.

**Reuse rule.** Keep the current checkpoints if source, feature order, split, training recipe, seed and selection rule agree. Recover logs before considering any training. If a material mismatch remains, identify precisely which evidence is invalid and what would be required before authorizing a rerun. Never select a seed for closeness. Separate previously inspected test results from prospective evidence. Existing automatic downloads and one-click Colab links stay available wherever supported. Do not run a legacy all-in-one wrapper.

## Publication register

| Exhibits | Required presentation and evidence |
|---|---|
| Figs. 1–3, Tables 1–2 | Attribute the network topology, training/deployment distinction, framework overview and two background comparisons. Preserve grouping and captions. No literature reruns. |
| Figs. 4–5, Tables 5–8 | Scenario flow, shape and parameter summary, dataset widths, grouped class distribution, metric definitions and split-specific settings. Keep absent classes distinct from zero. |
| Fig. 6, Algorithm 1, Tables 3–4 | Grouped workflow, numbered method crosswalk, quadrant key and labelled illustrative ranking. Preserve unresolved attribution differences. |
| Fig. 7 | Show the published training and evaluation roles. Explicitly mark any stage without corresponding evidence. |
| Fig. 8a–c, Tables 9–11 | Match the two-over-one layout, line colors and early-stop annotations. Use the published class order, precision, recall, F1, support, accuracy, macro and weighted rows. Place original and local values side by side with signed differences. |
| Tables 12–14 | Four rows per case, original five-column order and percentages. Show missing values explicitly. |
| Figs. 9–11 | Three paired IG/LIME horizontal charts. Retain ten ranks, three separate colored scores, numeric labels and common scale. Show author labels only where mappings are valid. |
| Tables 15–17 | Eight rows per case grouped by family, attribution method and model state. Retain decimal precision and the paired score column. |
| Tables 18–19 | Preserve the seven-row assessment and five-row trade-off summary. Distinguish reported criteria from locally measured outcomes. |

If the release cannot be obtained, issue a **partial reproduction** with unresolved cells and differences intact. Do not create proxy experiments or infer missing parameters. Parts B and C remain paused.
