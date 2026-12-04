#!/usr/bin/env python3
"""Evaluate a labeled binary bark-detection prediction CSV.

Columns: sample_id,dog_id,split,ground_truth,predicted
Labels: bark or no_bark. Splits: train, validation, or test.
A dog_id may appear in only one split to prevent dog-level leakage.
This script evaluates supplied predictions; it does not create them.
"""
from __future__ import annotations
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

LABELS = {"bark", "no_bark"}
SPLITS = {"train", "validation", "test"}
REQUIRED = {"sample_id", "dog_id", "split", "ground_truth", "predicted"}


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV is missing a header row.")
        missing = REQUIRED - set(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV contains no evaluation rows.")

    ids: set[str] = set()
    dog_splits: dict[str, set[str]] = defaultdict(set)
    for line, row in enumerate(rows, start=2):
        for key in REQUIRED:
            row[key] = (row.get(key) or "").strip()
        if not row["sample_id"] or not row["dog_id"]:
            raise ValueError(f"Line {line}: sample_id and dog_id are required.")
        if row["sample_id"] in ids:
            raise ValueError(f"Line {line}: duplicate sample_id {row['sample_id']!r}.")
        ids.add(row["sample_id"])
        if row["split"] not in SPLITS:
            raise ValueError(f"Line {line}: invalid split {row['split']!r}.")
        for field in ("ground_truth", "predicted"):
            if row[field] not in LABELS:
                raise ValueError(f"Line {line}: {field} must be bark or no_bark.")
        dog_splits[row["dog_id"]].add(row["split"])

    leaked = {dog: sorted(s) for dog, s in dog_splits.items() if len(s) > 1}
    if leaked:
        sample = "; ".join(f"{dog} ({','.join(s)})" for dog, s in list(leaked.items())[:5])
        raise ValueError(f"Dog-level split leakage detected: {sample}")
    return rows


def evaluate(rows: list[dict[str, str]]) -> dict:
    tp = sum(r["ground_truth"] == "bark" and r["predicted"] == "bark" for r in rows)
    tn = sum(r["ground_truth"] == "no_bark" and r["predicted"] == "no_bark" for r in rows)
    fp = sum(r["ground_truth"] == "no_bark" and r["predicted"] == "bark" for r in rows)
    fn = sum(r["ground_truth"] == "bark" and r["predicted"] == "no_bark" for r in rows)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall else None)
    fpr = fp / (fp + tn) if fp + tn else None
    rnd = lambda value: round(value, 6) if value is not None else None
    return {
        "samples": len(rows),
        "dogs": len({r["dog_id"] for r in rows}),
        "confusion_matrix": {"true_positive_bark": tp, "false_positive_bark": fp,
                             "false_negative_bark": fn, "true_negative_no_bark": tn},
        "metrics": {"precision": rnd(precision), "recall": rnd(recall),
                    "f1": rnd(f1), "false_positive_rate": rnd(fpr),
                    "accuracy": rnd((tp + tn) / len(rows))},
        "warning": "Results depend on label quality and sample representativeness. "
                   "This does not assess calibration or test-set independence."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--split", choices=sorted(SPLITS), default="test")
    args = parser.parse_args()
    if not args.csv_file.is_file():
        parser.error(f"File does not exist: {args.csv_file}")
    try:
        rows = load_rows(args.csv_file)
        chosen = [r for r in rows if r["split"] == args.split]
        if not chosen:
            raise ValueError(f"No rows found for split {args.split!r}.")
        print(json.dumps({"split": args.split, **evaluate(chosen)}, indent=2))
    except (OSError, ValueError) as exc:
        print(f"Evaluation error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
