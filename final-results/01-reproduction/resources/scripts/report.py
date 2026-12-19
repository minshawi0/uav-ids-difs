"""Summarize validated runs, including repeat support and DIFS exclusions."""

import csv
import json

from preproc_lib import ID_COLUMNS, UNSAFE
from preprocess import OUT, REPORTS, digest


def read(path):
    return json.loads(path.read_text())


def generate():
    lines = [
        "# UAV-NIDD preprocessing and evaluation",
        "",
        "All counts below come from the current local manifests. See the README for audit decisions and limitations.",
        "",
        "## Deduplication variants",
        "",
        "| Scenario | Class | Labelled | All fields | Without clocks and frame IDs | Parsed default | Paper |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for k in ["uav", "ap"]:
        v = read(OUT / k / "stats.json")["variants"]
        for c in sorted(v["labelled"]):
            nums = [
                str(v[n].get(c, "—"))
                for n in ["labelled", "all", "without_clocks", "parsed", "paper"]
            ]
            lines.append(f"| {k} | {c} | " + " | ".join(nums) + " |")
    lines += [
        "",
        "## Saved splits",
        "",
        (
            "The last column is the maximum test accuracy for a deterministic function of the saved features. "
            "Train matches with a different label are a separate diagnostic."
        ),
        "",
        "| Run | Parsed unique | Conflict rows before split | Train | Val | Test | Removed after transform | Same X+Y in train | Different Y in train | Test ceiling |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    class_rows = []
    results, rankings, rare = [], [], []
    for f in sorted(OUT.rglob("stats.json")):
        path = f.parent
        s = read(f)
        if s.get("schema") != 2 or s["key"] not in ["uav", "ap"]:
            continue
        name = str(path.relative_to(OUT))
        n = s["rows_saved"]
        o = s["overlap"]
        lines.append(
            f"| {name} | {s['parsed_unique']} | {s['conflicting_rows']} | {n['train']} | {n['val']} | {n['test']} | {s['parsed_unique'] - sum(n.values())} | {o['same_xy']} | {o['different_label']} ({o['different_label_share']:.3%}) | {o['test_ceiling']:.3%} |"
        )
        if not (path / "metrics.json").exists():
            continue
        m = read(path / "metrics.json")
        if m["manifest"] != digest(f) or m["model"] != digest(path / "cnn.pt"):
            raise ValueError(f"stale model in {name}")
        for group in ["all_test", "unambiguous_test"]:
            r = m[group]
            for label in sorted(s["variants"]["parsed"]):
                item = r[label]
                class_rows.append(
                    [
                        name,
                        group,
                        label,
                        int(item["support"]),
                        item["precision"],
                        item["recall"],
                        item["f1-score"],
                    ]
                )
            results.append(
                f"| {name} | {len(m['validation_loss'])} | {m['train_rows']} | {group} | {int(r['macro avg']['support'])} | {r.get('accuracy', r['weighted avg']['recall']):.3%} | {r['macro avg']['f1-score']:.4f} |"
            )
        for c, count in s["variants"]["parsed"].items():
            if count < 50:
                a = m["all_test"][c]
                rare.append(
                    f"| {name} | {c} | {s['seed']} | {int(a['support'])} | {a['f1-score']:.4f} |"
                )
        if (path / "difs.json").exists():
            d = read(path / "difs.json")
            top = d["top10"]
            if (
                d["model"] != m["model"]
                or len(set(top)) != 10
                or set(top) & (ID_COLUMNS | UNSAFE | set(s["categorical_columns"]))
                or not set(top) <= set(s["max_abs_z"])
            ):
                raise ValueError(f"invalid DIFS run in {name}")
            rankings.extend([f"### {name}", "", ", ".join(f"`{c}`" for c in top), ""])
    lines += [
        "",
        "## CNN checks",
        "",
        "One-epoch runs are integration checks only. Both rows use the same checkpoint. The second excludes test vectors with multiple labels anywhere in the saved data.",
        "",
        "| Run | Epochs | Train rows | Evaluation | Support | Accuracy | Macro F1 |",
        "|---|---:|---:|---|---:|---:|---:|",
        *results,
        "",
        "## Classes with fewer than 50 parsed rows",
        "",
        "Each seed is a separate split and fit. Reusing a tiny pool does not create independent observations.",
        "",
        "| Run | Class | Seed | Test support | F1 |",
        "|---|---|---:|---:|---:|",
        *rare,
        "",
        "## DIFS diagnostic top tens",
        "",
        "No known identifier or encoded feature is allowed. Treat names as export positions pending schema confirmation.",
        "",
        *rankings,
    ]
    REPORTS.mkdir(exist_ok=True)
    if class_rows:
        with (REPORTS / "class_metrics.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["run", "evaluation", "class", "support", "precision", "recall", "f1"])
            writer.writerows(class_rows)
        lines.extend(["[Per-class precision, recall, F1 and support](class_metrics.csv)", ""])
    (REPORTS / "preprocessing_report.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    generate()
