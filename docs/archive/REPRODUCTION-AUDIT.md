# Part A · Reproduction audit

**19 December 2026 · Estimated evidence coverage 31/100 · Partial reproduction**

[Roadmap](REPRODUCTION-ROADMAP.md) · [Paper and original exhibits](https://www.mdpi.com/2504-446X/10/7/503) · [Audited project snapshot](https://github.com/minshawi0/uav-ids-difs/tree/c178d94f0a3c5290e6a422af0f30a8ccf9edcfd4) · [Authors’ cited notebook](https://github.com/saleemsar/UAV-ADV/blob/14c772eb488e362e17ce200f5aa26a88c4067649/UAV_Functional.ipynb)

**Decision.** Keep the saved clean results as comparisons. The current rankings establish repeatability of a local interpretation. Neither robustness results block has been reproduced. Retire the claim that DIFS is finished. Preserve all historical files. No new experiment, training, model selection or implementation change was made in this audit.

## What is reliable

| Paper case | Saved comparison | Test rows, ours / paper | Accuracy, ours / paper | Macro F1, ours / paper | Interpretation |
|---|---|---:|---:|---:|---|
| UAV1 · Table 9 | [UAV R2](../../final-results/01-reproduction/02-uav/round-2/) | 169,513 / 169,482 | 96.28% / 96% | 85.97% / 86% | Aggregate agreement only at whole percentages. Only one class support matches. |
| UAV2 · Table 10 | [AP R2](../../final-results/01-reproduction/01-access-point/round-2/) | 126,248 / 126,248 | 95.99% / 96% | 94.63% / 97% | All 11 supports match. Macro F1 trails by 2.37 points. |
| UAV3 · Table 11 | [GCS R4 42a](../../final-results/01-reproduction/03-gcs/round-4/42a/A/) | 74,779 / 74,779 | 90.33% / 94% | 67.36% / 62% | All 10 supports match. Best observed after test review. Neither metric matches. |

**UAV correction.** The final-results index linked Round 2 but displayed Round 1. The two [run records](../../final-results/01-reproduction/02-uav/all-runs.csv), scenario PDF and round reports are consistent. The index now uses the correct Round 2 scores. Round 1 classified 122,281 of 126,548 correctly (96.63%, macro F1 95.27%). Round 2 classified 163,213 of 169,513 correctly (96.28%, macro F1 85.97%). These are separate trained checkpoints. The one Reconnaissance case went from correct to Scanning, accounting arithmetically for 7.69 of the 9.30 points lost in macro F1. This does not establish why training differed.

**Coverage estimate.** An audit judgement, independent of model accuracy. Data and split provenance 11/15, clean CNN and repeated evaluation 12/20, DIFS 6/20, all-feature robustness 0/15, constrained evaluation and hardening 0/20, presentation and traceability 2/10. Credit reflects usable artifacts, with deductions for unconfirmed splits, selected runs, missing attribution branch, different evaluation populations and absent paper exhibits. Zero of 36 published robustness rows has a local counterpart. No credit for auxiliary work.

## Evidence and limits

The publication controls the target. Numbers and section references below refer to Alsaraireh, Al-Fayoumi and Alnabhan, *Drones* 10(7), 503, [DOI](https://doi.org/10.3390/drones10070503). The audit uses the HTML article, rendered figures and captions, Tables 1–19, Equations 1–11 and Algorithm 1. The [cited code tree](https://github.com/saleemsar/UAV-ADV/tree/14c772eb488e362e17ce200f5aa26a88c4067649) contains a README and one notebook referencing external Drive CSVs. It provides several inconsistent examples, including different holdouts and short runs with batch 32. It cannot identify which execution produced each published table. No clean files, exact partitions, model weights or per-seed logs are present there.

I matched local evidence to Git blob IDs or read files at the pinned commit. The ten baseline/source notebooks in part1 match their reproduction-folder copies. I inspected the four DIFS notebooks, reports, saved graphs, scripts and manifests. For all 18 clean checkpoint entries I checked weight tensor dimensions and SHA-256 against run checks, then recomputed accuracy, class precision, recall, F1, support, macro and weighted results from confusion matrices against classes.csv and test.json. I checked the three saved ranking files against score arithmetic and top-ten exports. These are file consistency checks. No forward pass, retraining, claim of author checkpoint identity or independent recovery of missing figure coordinates is implied. Historical pilots and supplementary runs are outside the numerical sign-off.

### How to read the checklist

Exact match applies to the specified property only. Partial match means materially incomplete or different. Incorrect identifies a contradicted claim or substitution. Missing means no corresponding artifact. Unverifiable means evidence cannot resolve the choice. Time is shared across rows with the same work package, in person-hours. Count each package only once. See the [roadmap](REPRODUCTION-ROADMAP.md).

| Paper section, equation, table or figure | What the authors did | What we implemented | Status | Required correction | Estimated remaining time |
|---|---|---|---|---|---|
| Highlights, abstract, §1, §4.1 | Separate clean detection, robustness, resilience and operational validity | Clean accuracy and attribution diagnostics only | partial match | Separate claims by metric and evidence. Keep headline claims attributed. | F · 6–12 h |
| §§2.1–2.4, Eq. 1 | Learning objective as background | Weighted empirical classification loss | partial match | Explain the class weighting with the CNN evidence. | B · 6–12 h |
| Eq. 2, Table 1 | Background contrast of training compromise and inference threats | No dedicated three-column comparison | missing | Cite the six comparison dimensions. No poisoning study belongs in scope. | F · 6–12 h |
| Eqs. 3, 4, 5 | Threat model and two reported evaluation families | No matching baseline observations | missing | Account for both families in Tables 12–14. Reconcile §2 input domain with §4 scaling. | D · 12–24 h |
| §3, Table 2 | Literature matrix covering eight predecessors and DIFS | No comparable matrix | missing | Attribute the six-column comparison as literature. Do not rerun the cited studies. | F · 6–12 h |
| §§4.2.1, 5.1, Table 5 | Three UAV-NIDD scenarios, reported widths 45, 51, 85 | Raw widths include the label. CNN inputs are 44, 50, 84 | unverifiable | Obtain the ordered predictor dictionary and label convention. Never add the target as a feature. | A · 4–8 h |
| Table 6 · AP and GCS | Per-class totals | 11/11 and 10/10 totals agree after label alignment | exact match | Preserve counts and provenance. Record identity remains open. | 0 h |
| Table 6 · UAV | 13 class totals | 10/13 agree after split filtering. Three differences below | partial match | Obtain the cleaned export and exclusion log. Never trim to a quota. | A · 4–8 h |
| §4.2.1 · cleaning | Numeric medians, categorical modes and label codes, standard scaling | Training-only fitting, alphabetical codes, unknown −1 and scaling of encoded columns too. Added parsing, deduplication and isolation rules | partial match | Confirm fit population, dtypes, categorical scaling, duplicate policy, missing tokens and label mapping. | A · 4–8 h |
| §4.2.1 · split | Stratified 70/15/15 | Round 1 targets those ratios. UAV filters later duplicates and GCS groups equal inputs | partial match | Preserve as prose-aligned evidence, report realized sizes. | A · 4–8 h |
| §5.3 vs Tables 9–11 | 70/30 in setup. Supports suggest roughly 20% tests | Round 2 comparisons use nominal 70/10/20. GCS explicitly uses published supports | unverifiable | Require row IDs and actual split order. Flag quota matching as circular evidence. | A · 4–8 h |
| §4.2.2 · dimensions | Three convolution widths 64/128/256, pooling by two and dense widths 512/256 | Matching widths and flattening in all models, dropout 0.3 | exact match | Retain these layers and weights. | 0 h |
| §4.2.2, Fig. 5 · order | Descriptive layer list, class-dependent outputs. Cited notebook places batch normalization before ReLU in inspected CNNs | Conv1d kernel 3, padding 1, ReLU then batch normalization and pool. Logits for loss, softmax for probabilities. 13/11/10 outputs | unverifiable | Resolve order and actual per-case dimensions. Logits with cross-entropy are appropriate. Do not silently reorder saved networks. | B · 6–12 h |
| §4.2.2, Table 8 · optimizer | Inverse-frequency cross-entropy, Adam, learning rate 0.001 | Same objective and optimizer in baseline notebooks | exact match | Keep implementation. | 0 h |
| Table 8 · initial settings | Batch 2,048, cap 20, patience 5, dropout 0.3 | Table 8 preset matches these values | exact match | Retain as table interpretation. | 0 h |
| §§4.2.2, 6.1 · schedule and checkpoint | Plateau scheduling, best restore, text patience 10, Fig. 8 describes 25 epochs | Scheduler patience 3, minimum weighted validation loss, earliest strict best, early-stop patience 5. GCS R3 also compared ordinary loss and accuracy | unverifiable | Request actual scheduler, stopping metric, patience and histories. Separate GCS alternatives. | B · 6–12 h |
| §5.3 · environment | Python 3.8, torch 1.9.0, sklearn 1.0.2, RTX 3090 | Modern Colab environment. UAV R2 settings show torch 2.14.1+cu130 and sklearn 1.6.1. CUDA alone does not identify the device | partial match | Record per-run versions and hardware. Do not claim original environment parity. | B · 6–12 h |
| §5.3 · statistics | Three seeds, means and standard deviations | AP R3 and GCS R4 have fixed-split training repeats. UAV lacks a comparable series. Headline runs selected after viewing results | partial match | Confirm seed roles and reporting population. Keep retrospective choices distinct from seed summaries. | B · 6–12 h |
| §5.2, Table 7 · clean | Accuracy, precision, recall, F1 | Recomputed class and aggregate metrics agree with saved files | exact match | Retain supports and zero-denominator handling. | 0 h |
| §5.2, Table 7 · robustness | ASR conditions on initially correct cases. Robust accuracy is its complement | No paired correctness counts | missing | Require shared denominators and retain ordinary clean accuracy separately. | D · 12–24 h |
| §6.1, Table 9 | UAV class report | Aggregate rounding agreement, material class differences | partial match | Keep 13 classes in paper order plus summary rows and supports. | B · 6–12 h |
| §6.1, Table 10 | AP class report | Equal support, lower macro F1. Reconnaissance F1 is 0.8 on four rows | partial match | Keep 11 classes and aggregates. Its F1 gap explains about 1.82 points of the macro gap using printed scores. | B · 6–12 h |
| §6.1, Table 11 | GCS class report | Equal support, accuracy and macro F1 diverge. 42a is unstable | partial match | Keep 10 classes and aggregates. Show seed statistics next to 42a. | B · 6–12 h |
| §4.3, Eq. 6, Algorithm 1 lines 1–7 | Mean absolute attribution, with difficult-case local validation | Mean absolute IG, standardized zero, true logits, 256 steps, up to 64 validation cases per class | partial match | Keep the arithmetic. Verify baseline, target, sample, normalization order and integration settings. | C · 8–16 h |
| §§4.3, 6.3–6.4, Algorithm 1 line 6 | Prose uses LIME for validation, pseudocode combines attributions, figures and tables separate IG and LIME | One lowest true-class probability example per sampled class, 1,024 LIME draws. No global LIME branch | missing | Obtain the aggregation and sampling specification. Local weights alone cannot populate the LIME panels. | C · 8–16 h |
| §4.3, Eq. 7, Algorithm 1 lines 8–17 | Class clustering on training observations, silhouette choice, test F1 change | Up to 512 training rows per class, candidate counts 2–5, own centroid, benign unchanged, sampled validation macro F1 | partial match | Resolve population, clustering representation, evaluation split, averaging and benign policy. Distinguish validation estimates from the published test measure. | C · 8–16 h |
| Eq. 8, §6.3, Algorithm 1 lines 18–22 | Equal weighting of normalized components and ten highest scores | Min–max normalization, equal weights and sorted top10.csv for IG only | partial match | Preserve arithmetic. Verify normalization, ties and ranking universe separately for both methods. | C · 8–16 h |
| Table 3, §4.3.1 | Four high/low combinations. Prose emphasizes jointly high features | A positive-drop intersection of two top tens with conservative ties | incorrect | Remove the interpretation that 3/5/4 are the published subset sizes. Show a two-by-two key. Thresholds are unspecified. | C · 8–16 h |
| §4.3.2, Table 4 | Five-row worked example, three score columns | Project rankings are empirical and do not include the illustration | missing | Cite as illustrative. Preserve printed rounding and keep it separate from measured ranks. | F · 6–12 h |
| Algorithm 1 as a whole | One numbered procedure with 22 lines | Distributed across explanation and ranking notebooks with population and method changes | partial match | Publish a line-to-evidence crosswalk with unresolved steps clearly marked. | C · 8–16 h |
| §4.4, Eqs. 9, 10, 11 | Restricted scope, functional bounds and consistency constraints | No evidence for any of these three checks. Ranking alone cannot establish operational validity | missing | Require evidence of scope, bounds and validity separately. Record unconfirmed details as unknown. | E · 10–18 h |
| §4.5, Table 8 | Clean plus augmented data, stated 70/15/15 repartition, ten further epochs. Published bound 0.03 | Only clean checkpoints. No matched hardened weights or provenance | missing | Resolve sample lineage, independence, units and run identities before interpreting comparisons. | E · 10–18 h |
| §6.2, Table 12 | UAV, two evaluation families × initial/retrained | 0/4 rows | missing | Four rows, five columns, percent units. Retain attack-specific clean values. | D · 12–24 h |
| §6.2, Table 13 | AP, same four conditions | 0/4 rows | missing | Preserve AP row order and both initially correct denominators. | D · 12–24 h |
| §6.2, Table 14 | GCS, same four conditions | 0/4 rows | missing | Separate the two starting clean scores from Table 11. | D · 12–24 h |
| §6.4, Table 15 | UAV, two families × two attribution methods × two states | 0/8 rows | missing | Group method and state. Show decimal clean score and paired robust accuracy/ASR. | E · 10–18 h |
| §6.4, Table 16 | AP, same eight conditions | 0/8 rows | missing | Preserve the published regression as well as improvements. | E · 10–18 h |
| §6.4, Table 17 | GCS, same eight conditions | 0/8 rows | missing | Include every method and state, keeping decimal units. | E · 10–18 h |
| §7.1, Table 18 | Seven selected configurations and three binary assessments | No corresponding local evidence | missing | Preserve row order and check/cross layout. Require criteria or mark decisions unknown. | F · 6–12 h |
| §7.2, Table 19 | Five trade-offs in a four-column assessment | No paired timing, resource or robustness evidence | missing | Separate expected, published and locally evidenced outcomes. No inferred speedup. | F · 6–12 h |
| §§7.3–7.5, 8 and end matter | Generalization limits, related work, conclusions, availability and responsible use | No external validity evidence, partial provenance | partial match | Cite the article and dataset, distinguish estimates from measurements, state limitations and retain the dual-use framing. No transfer or future-work experiments. | F · 6–12 h |

## Visual audit

The local image review covered 20 PNGs and six PDFs in the four reproduction folders. The [publisher’s figures](https://www.mdpi.com/2504-446X/10/7/503) are the reference. Keep figure numbers, panel letters, reading order and units. Cite conceptual illustrations. For measured charts use only supported observations, separating author reference material from our output.

| Paper section, equation, table or figure | What the authors did | What we implemented | Status | Required correction | Estimated remaining time |
|---|---|---|---|---|---|
| Fig. 1 | Three-tier UAV, AP and ground network with threat callouts | Scenario descriptions | missing | Credit the topology and retain dashed links, tiers and callouts. | F · 6–12 h |
| Fig. 2 | Training and deployment diagram inside a threat boundary | No equivalent | missing | Keep two phases, legend, red boundary and directional arrows. | F · 6–12 h |
| Fig. 3 | Horizontal end-to-end overview with grouped phases | Project navigation diagram follows local rounds | partial match | Separate the paper pipeline from navigation. Mark incomplete stages. | F · 6–12 h |
| Fig. 4 | Three inputs merge into preprocessing and CNN flow with outputs | Notebooks perform parts of this flow | partial match | Retain three input boxes, preprocessing group, train/test forks and metric outputs. | F · 6–12 h |
| Fig. 5 | Layer summary with shapes and parameter counts | CNN explanation and saved weights | partial match | Render layer, output shape and parameter columns, totals and per-case widths. Flag order uncertainty. | B · 6–12 h |
| Fig. 6 | Green feature-selection group and white evaluation group | Separate ranking plots | partial match | Preserve two groups, branches, score merge and evaluation boundary. | F · 6–12 h |
| Fig. 7 | Augmentation, retraining and paired evaluation flow | No counterpart | missing | Cite the grouped flow and identify absent evidence. | F · 6–12 h |
| Fig. 8a–c | UAV/AP above GCS, blue precision, orange recall, green F1, stopping markers | Loss/accuracy histories and aggregate bars. No complete epoch-wise P/R/F1 | missing | Recover original histories and averaging. Preserve axes and actual stopping times. Never pad curves to 25. | B · 6–12 h |
| Fig. 9a–b | UAV IG and LIME top-ten panels | One IG-based list and separate importance graph. Different order and feature pool | partial match | Use paired horizontal panels, independent MPI/FPC/combined bars, numeric annotations, matching axes and legends. | C · 8–16 h |
| Fig. 10a–b | AP, same two panels | Stacked half-weight bars, no LIME ranking. Published leading label differs | partial match | Restore both panels and paper order for reference. Rank our results by measured scores. | C · 8–16 h |
| Fig. 11a–b | GCS, named flow descriptors in two panels | Positional fields prevent reliable name matching | unverifiable | Confirm the column mapping before comparing. Do not infer identities from score proximity. | C · 8–16 h |

Figures 9–11 show green, orange and grey independent bars on a 0–1 scale. The displayed reference panels appear to repeat the importance-method legend even where the panel title changes. Preserve that discrepancy in a note. A plotted combined score is neither a probability nor reduced-model accuracy. Exact raw plotting values are unavailable. The project’s overview images, loss curves, PDFs and individual attribution plots are useful evidence but do not replace these figures.

## Data reconciliation

- **UAV and AP.** The [UAV notebook](../../part1/UAV-Round-2.ipynb) and [AP notebook](../../part1/AP-Round-2.ipynb) use CyberSaR-KAUST labeled archives with content checks. Blank labels, aliases, hex conversion, a 90% parsing threshold and parsed feature-plus-label deduplication affect which rows survive. The retained-identifier path codes UAV arp.hw.type, ip.dst, ip.proto and ip.ttl and AP wlan.seq, ip.proto and ip.ttl. These choices and the default reduced script path are distinct. The paper does not specify these exceptions. GCS R4 settings list a Tesla T4.
- **UAV.** Table 6 totals 847,406. The retained-identifier pipeline has 849,061 before cross-partition filtering and 847,565 after. Saved DDoS 193,180 (+9), DoS 4,928 (+1,715), Normal 6,358 (−1,565). The earlier preprocessing report’s DoS 3,213 uses a different feature key. It does not describe the selected CNN. Round 1 used 594,339 / 126,678 / 126,548. Round 2 used 594,339 / 83,713 / 169,513. Row arrays confirm all earlier test rows plus 42,965 prior validation rows and the same training set. The 20% target is rounded. The historical UAV PDF uses “exactly” for this rounded proportion. The row counts and both runs’ scores in that PDF are correct.
- **AP.** Table 6 totals 631,239. Recorded sizes changed from 441,867 / 94,686 / 94,686 to 441,867 / 63,124 / 126,248. R2 draws test first, so equal training sizes do not prove equal training rows. Its [manifest](../../final-results/01-reproduction/01-access-point/round-2/stats.json) reports zero identical train/test feature-label pairs but 3,681 test rows with another label at the same training input. That share is not a mathematical accuracy ceiling.
- **GCS.** [Source check](../../final-results/01-reproduction/03-gcs/GCS-source-check.json) and [notebook](../../part1/GCS-Round-4.ipynb) use Figshare archive 48745870, an XLSX payload under a CSV filename. The smaller alternate GCS export is excluded. From 823,632 source rows, 373,891 unique labeled records remain. Positions A and C use training codes, 25 entries in E require imputation. Header alignment remains unresolved. Identical groups stay together. R1 used 261,743 / 56,096 / 56,052. R2–4 used 261,743 / 37,369 / 74,779. The 18,727 transferred validation rows were chosen to reach the paper's class counts. This demonstrates feasibility only.
- **Independence.** Previous validation cases entered subsequent tests, and results informed which rounds were highlighted. The files support retrospective comparisons. The exact author split and an independent prospective evaluation cannot be certified.

## Numerical ledger

The [AP](../../final-results/01-reproduction/01-access-point/all-runs.csv), [UAV](../../final-results/01-reproduction/02-uav/all-runs.csv) and [GCS](../../final-results/01-reproduction/03-gcs/all-runs.csv) summaries are indexed below. Values are percentages. Epochs show selected / completed. GCS R3 B and C selected identical weights from one history.

| Case and run | Correct / tested | Accuracy | Macro F1 | Epochs |
|---|---:|---:|---:|---:|
| UAV R1 | 122281 / 126548 | 96.6282 | 95.2656 | 17 / 20 |
| UAV R2 | 163213 / 169513 | 96.2835 | 85.9653 | 4 / 9 |
| AP R1 | 91705 / 94686 | 96.8517 | 96.9900 | 5 / 10 |
| AP R1 repeat | 91084 / 94686 | 96.1958 | 96.6251 | 4 / 9 |
| AP R2 | 121189 / 126248 | 95.9928 | 94.6326 | 1 / 6 |
| AP R3 43 | 118790 / 126248 | 94.0926 | 93.2974 | 1 / 6 |
| AP R3 44 | 119296 / 126248 | 94.4934 | 86.4898 | 7 / 12 |
| AP R3 45 | 118437 / 126248 | 93.8130 | 88.9695 | 3 / 8 |
| GCS R1 | 44001 / 56052 | 78.5003 | 64.5940 | 8 / 13 |
| GCS R2 | 51151 / 74779 | 68.4029 | 64.4875 | 19 / 20 |
| GCS R3 A | 63191 / 74779 | 84.5037 | 66.8043 | 10 / 15 |
| GCS R3 B and C | 63797 / 74779 | 85.3141 | 66.9113 | 8 / 15 |
| GCS R4 42a | 67550 / 74779 | 90.3328 | 67.3581 | 8 / 13 |
| GCS R4 42b | 47551 / 74779 | 63.5887 | 61.4973 | 5 / 10 |
| GCS R4 43 | 59177 / 74779 | 79.1359 | 65.1988 | 11 / 16 |
| GCS R4 44 | 60594 / 74779 | 81.0308 | 66.9444 | 17 / 20 |
| GCS R4 45 | 56455 / 74779 | 75.4958 | 63.5865 | 11 / 16 |

Seeds 43–45 give AP 94.13 ± 0.34 accuracy and 89.59 ± 3.45 macro F1, GCS 78.55 ± 2.81 and 65.24 ± 1.68 respectively, using sample standard deviations in points. GCS 42a and 42b differ by 26.74 accuracy points. The paper gives no run IDs that tie these seeds to its reported means.

### Class-by-class reconciliation

P, R and F1 are fractions. Differences are local minus the **printed** paper values in percentage points, rounded only for display. Support differences are counts. The publication rounds scores, so small differences cannot resolve equality of underlying predictions. The GCS comparison uses 42a.

### Table 9 · [Saved report](../../final-results/01-reproduction/02-uav/round-2/test.json)

| Class | Local P / R / F1 | Difference in points P / R / F1 | Local support | Δ rows |
|---|---|---|---:|---:|
| Brute-Force | 1.0000 / 0.9990 / 0.9995 | 0.00 / -0.10 / -0.05 | 35339 | 154 |
| DDoS | 1.0000 / 0.9999 / 0.9999 | 0.00 / -0.01 / -0.01 | 38805 | 171 |
| De-authentication | 0.7362 / 0.9063 / 0.8124 | -14.38 / 21.63 / 4.24 | 2934 | 13 |
| DoS | 0.8542 / 1.0000 / 0.9213 | -1.58 / 2.00 / 0.13 | 246 | -397 |
| Fake Landing | 0.4907 / 1.0000 / 0.6583 | 2.07 / 0.00 / 1.83 | 4832 | 22 |
| ICMP Flooding | 1.0000 / 1.0000 / 1.0000 | 0.00 / 0.00 / 0.00 | 9551 | 42 |
| GPS Jamming | 1.0000 / 1.0000 / 1.0000 | 0.00 / 0.00 / 0.00 | 8357 | 37 |
| MITM | 0.9994 / 0.8361 / 0.9105 | -0.06 / 1.61 / 1.05 | 30450 | 133 |
| Normal | 1.0000 / 1.0000 / 1.0000 | 0.00 / 0.00 / 0.00 | 1278 | -307 |
| Reconnaissance | 0.0000 / 0.0000 / 0.0000 | 0.00 / 0.00 / 0.00 | 1 | 0 |
| Scanning | 0.9994 / 1.0000 / 0.9997 | -0.06 / 0.00 / -0.03 | 1813 | 7 |
| UDP Flooding | 1.0000 / 0.9987 / 0.9994 | 0.00 / -0.13 / -0.06 | 30688 | 133 |
| Replay | 0.9401 / 0.8174 / 0.8744 | 10.01 / -13.26 / -1.56 | 5219 | 23 |
| macro avg | 0.8477 / 0.8890 / 0.8597 | -0.23 / 0.90 / -0.03 | 169513 | 31 |
| weighted avg | 0.9787 / 0.9628 / 0.9667 | -0.13 / 0.28 / 0.67 | 169513 | 31 |

### Table 10 · [Saved report](../../final-results/01-reproduction/01-access-point/round-2/test.json)

| Class | Local P / R / F1 | Difference in points P / R / F1 | Local support | Δ rows |
|---|---|---|---:|---:|
| Brute-Force | 1.0000 / 0.9988 / 0.9994 | 0.00 / -0.12 / -0.06 | 34502 | 0 |
| DDoS | 0.5637 / 0.9870 / 0.7176 | -0.63 / -1.30 / -1.24 | 6318 | 0 |
| De-authentication | 0.9972 / 0.8447 / 0.9146 | -0.28 / -0.53 / -0.54 | 31098 | 0 |
| DoS | 0.9996 / 1.0000 / 0.9998 | -0.04 / 0.00 / -0.02 | 4722 | 0 |
| Evil Twin | 0.9980 / 0.9985 / 0.9983 | -0.20 / -0.15 / -0.17 | 2007 | 0 |
| Fake Landing | 0.9816 / 0.9984 / 0.9899 | -1.84 / -0.16 / -1.01 | 4917 | 0 |
| MITM | 0.9950 / 0.9970 / 0.9960 | -0.50 / -0.30 / -0.40 | 1003 | 0 |
| Normal | 0.9998 / 0.9967 / 0.9983 | -0.02 / -0.33 / -0.17 | 25908 | 0 |
| Reconnaissance | 0.6667 / 1.0000 / 0.8000 | -33.33 / 0.00 / -20.00 | 4 | 0 |
| Replay | 0.9965 / 0.9982 / 0.9974 | -0.35 / -0.18 / -0.26 | 1705 | 0 |
| Scanning | 0.9970 / 0.9998 / 0.9984 | -0.30 / -0.02 / -0.16 | 14064 | 0 |
| macro avg | 0.9268 / 0.9836 / 0.9463 | -3.32 / -0.64 / -2.37 | 126248 | 0 |
| weighted avg | 0.9762 / 0.9599 / 0.9636 | -0.38 / -0.01 / -0.64 | 126248 | 0 |

### Table 11 · [Saved report](../../final-results/01-reproduction/03-gcs/round-4/42a/A/test.json)

| Class | Local P / R / F1 | Difference in points P / R / F1 | Local support | Δ rows |
|---|---|---|---:|---:|
| Benign | 0.6429 / 0.9474 / 0.7660 | 22.29 / -0.26 / 18.60 | 19 | 0 |
| Bruteforce | 0.9990 / 0.9966 / 0.9978 | -0.10 / 0.66 / 0.78 | 2032 | 0 |
| DDoS | 1.0000 / 1.0000 / 1.0000 | 0.00 / 0.00 / 0.00 | 18773 | 0 |
| De-authentication | 0.0312 / 0.3295 / 0.0570 | 3.12 / 32.95 / 5.70 | 264 | 0 |
| DoS | 0.9954 / 0.9344 / 0.9639 | 0.54 / -6.56 / -3.61 | 41337 | 0 |
| Evil Twin | 0.0635 / 0.3333 / 0.1067 | 6.35 / 33.33 / 10.67 | 12 | 0 |
| Fake Landing | 0.5988 / 0.9898 / 0.7462 | 12.88 / 47.98 / 25.62 | 98 | 0 |
| MITM | 0.9189 / 0.7571 / 0.8302 | 10.89 / -9.29 / 0.02 | 494 | 0 |
| Reconnaissance | 0.4060 / 0.9993 / 0.5774 | -0.40 / -0.07 / -0.26 | 2857 | 0 |
| Scanning | 0.9996 / 0.5277 / 0.6908 | -0.04 / -1.23 / -0.92 | 8893 | 0 |
| macro avg | 0.6655 / 0.7815 / 0.6736 | 5.55 / 10.15 / 5.36 | 74779 | 0 |
| weighted avg | 0.9700 / 0.9033 / 0.9221 | 0.00 / -3.67 / -1.79 | 74779 | 0 |

## DIFS evidence and exclusions

| Case | Saved ranking | Validation rows | Ranked / model inputs | Sample macro F1 | Positive / unchanged / negative drops | Extra joint flag |
|---|---|---:|---:|---:|---:|---:|
| UAV | [IG ranking](../../final-results/01-reproduction/04-difs/02-uav/colab/ranking.csv) | 769 | 25 / 44 | 96.4840% | 3 / 20 / 2 | 3 |
| AP | [IG ranking](../../final-results/01-reproduction/04-difs/01-access-point/phase-2/ranking.csv) | 642 | 27 / 50 | 97.5717% | 5 / 17 / 5 | 5 |
| GCS | [IG ranking](../../final-results/01-reproduction/04-difs/03-gcs/colab/ranking.csv) | 498 | 76 / 84 | 73.2205% | 20 / 44 / 12 | 4 |

Each folder contains the exact exclusion list, sample IDs and scores. UAV/AP omit identifier, timing, categorical or suspect inputs from ranking. GCS omits positions 1–4 and constants 26–29. The authors do not specify these exclusions. The validation subsets weight rare classes differently from the full tests. Scores above cannot replace Tables 9–11. Weak local fits and one local example per class cannot establish global LIME agreement. No reduced-input CNN is required simply because the paper reports ten ranked features.

## Conflicts that affect acceptance

1. The text gives 70/15/15 and 70/30, while class supports suggest a different allocation. Section 5.3 promises three-seed means and dispersion. Single printed supports and absent per-seed histories cannot identify those runs. Figure 8 and Table 8 disagree on duration. The examples in the linked code do not resolve those conflicts.
2. Figure 6 and §6.4 distinguish attribution alternatives. Algorithm 1 mentions combination, while Eq. 6 defines a mean absolute score. Table 3 has no numerical cutoffs. Do not choose whichever reading yields the nearest plot.
3. The introduction mentions PGD, while the result tables label the iterative family BIM. No separate PGD or poisoning experiment is justified. The unit interval in §2 and standardized features in §4 need reconciliation. The augmentation lineage, actual evaluation denominator, iteration configuration and distinct per-condition model identities remain unverified.
4. Tables 12–14 use percentages. Tables 15–17 use fractions. All 36 printed robust accuracy/ASR pairs are complementary at displayed precision. Clean values vary even between nominally initial rows. The ASR definition covers any newly wrong prediction, while §6.2 also discusses prediction as normal. Retain that distinction.
5. Section 6.4’s UAV LIME/BIM statement gives 99.91% where Table 15 implies 99.99%. Table 16 shows AP IG/FGSM losing 24.58 clean points and 5.61 robust points after retraining. This contradicts universal improvement and the small-loss generalization in Table 19. Section 7.2 mixes comparison groups for GCS. The abstract’s headline, §7.3 estimates and the efficiency, memory and transfer claims lack corresponding local evidence. Do not turn them into acceptance thresholds.
6. Table 18 omits five of twelve possible retrained method combinations. Preserve its seven published rows as a summary only. Never fill missing observations with a checkmark, zero or a copied reference score.

## Excluded from Part A

Preserve historical one-epoch smoke runs, alternate identifier profiles, block splits, extra checkpoint searches, the positive-drop intersection and random missing-data trials as supplementary records. They do not satisfy publication rows. The legacy [shell wrapper](../../scripts/reproduce.sh) defaults to one epoch, includes supplementary work and omits the full three-scenario paper flow. The [legacy DIFS script](../../scripts/difs.py) and the [notebook results](../../final-results/01-reproduction/04-difs/) are different pipelines. Use the linked evidence, not the wrapper, to trace these results. No new classifier, alternative selector, auxiliary robustness trial or publication claim is authorized by this audit.
