#!/usr/bin/env python3
"""Create a conservative, metadata-only FSD50K Bark manifest.

This is a research screening aid, not commercial-use clearance. No audio is
downloaded, copied, or redistributed. Unknown/restrictive licenses fail closed.
"""
from __future__ import annotations
import argparse
import csv
import json
import sys
from pathlib import Path

ALLOWED = {"CC0", "CC-BY"}
DEV_SPLITS = {"train", "val"}


def normalize_license(value: object) -> str:
    """Whitelist exact license families; never treat BY-SA/BY-ND as plain BY."""
    import re

    raw = str(value or "").strip().lower().replace("_", "-")
    compact = raw.replace(" ", "")
    if not compact:
        return "UNKNOWN"

    if "sampling+" in compact or "samplingplus" in compact:
        return "CC-SAMPLING+"
    if any(token in compact for token in (
        "by-nc", "by-nc-", "attribution-noncommercial",
        "by-sa", "attribution-sharealike",
        "by-nd", "attribution-noderivatives",
    )):
        if "by-nc" in compact or "attribution-noncommercial" in compact:
            return "CC-BY-NC"
        if "by-sa" in compact or "attribution-sharealike" in compact:
            return "CC-BY-SA"
        return "CC-BY-ND"

    if compact in {"cc0", "cc-zero", "publicdomainzero"} or (
        "creativecommons.org/publicdomain/zero/" in compact
    ):
        return "CC0"

    # Accept only plain CC BY URLs (not BY-SA, BY-ND, or BY-NC variants).
    if re.search(r"creativecommons\\.org/licenses/by/(?:1\\.0|2\\.0|2\\.5|3\\.0|4\\.0)/?$", compact):
        return "CC-BY"
    if compact in {
        "cc-by", "ccby", "cc-by1.0", "ccby1.0", "cc-by2.0", "ccby2.0",
        "cc-by2.5", "ccby2.5", "cc-by3.0", "ccby3.0",
        "cc-by4.0", "ccby4.0", "attribution",
        "attribution1.0", "attribution2.0", "attribution2.5",
        "attribution3.0", "attribution4.0",
    }:
        return "CC-BY"
    return "UNKNOWN"


def get_license(record: object) -> object:
    if isinstance(record, dict):
        for key in ("license", "licence", "license_url", "license_name"):
            if record.get(key):
                return record[key]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", required=True, type=Path,
                        help="FSD50K labels/dev.csv or labels/eval.csv")
    parser.add_argument("--metadata", required=True, type=Path,
                        help="Matching dev_clips_info_FSD50K.json or eval metadata JSON")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--partition", choices=("dev", "eval"), required=True,
                        help="Official FSD50K source partition; required to validate split columns")
    parser.add_argument("--include-noncommercial", action="store_true",
                        help="Include CC-BY-NC clips in a separate noncommercial research manifest")
    args = parser.parse_args()
    try:
        metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
        if not isinstance(metadata, dict):
            raise ValueError("Clip metadata JSON must be an object keyed by Freesound ID.")
        counts = {"included_cc0_or_cc_by": 0, "included_noncommercial": 0,
                  "restricted_excluded": 0, "unknown_excluded": 0,
                  "not_bark": 0, "missing_metadata": 0}
        clips = []
        with args.labels.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None or not {"fname", "labels"}.issubset(reader.fieldnames):
                raise ValueError("Labels CSV must contain fname and labels columns.")
            has_split = "split" in reader.fieldnames
            if args.partition == "dev" and not has_split:
                raise ValueError("FSD50K dev CSV must contain a split column (train or val).")
            if args.partition == "eval" and has_split:
                raise ValueError("FSD50K eval CSV must not contain a split column.")
            for line, row in enumerate(reader, start=2):
                fname = (row.get("fname") or "").strip()
                if not fname:
                    raise ValueError(f"Labels CSV line {line}: fname is required.")
                if args.partition == "dev":
                    dataset_split = (row.get("split") or "").strip().lower()
                    if dataset_split not in DEV_SPLITS:
                        raise ValueError(
                            f"Labels CSV line {line}: dev split must be train or val; "
                            f"got {dataset_split!r}."
                        )
                else:
                    dataset_split = "eval"
                labels = [item.strip() for item in (row.get("labels") or "").split(",") if item.strip()]
                if "Bark" not in labels:
                    counts["not_bark"] += 1
                    continue
                record = metadata.get(fname)
                if record is None:
                    counts["missing_metadata"] += 1
                    continue
                raw_license = get_license(record)
                license_code = normalize_license(raw_license)
                if license_code in ALLOWED:
                    counts["included_cc0_or_cc_by"] += 1
                elif license_code == "CC-BY-NC" and args.include_noncommercial:
                    counts["included_noncommercial"] += 1
                elif license_code in {"CC-BY-NC", "CC-BY-SA", "CC-BY-ND", "CC-SAMPLING+"}:
                    counts["restricted_excluded"] += 1
                    continue
                else:
                    counts["unknown_excluded"] += 1
                    continue
                clips.append({
                    "sample_id": fname,
                    "source_dataset": "FSD50K",
                    "source_id": fname,
                    "dataset_split": dataset_split,
                    "audio_filename": f"{fname}.wav",
                    "labels": labels,
                    "license_code": license_code,
                    "license_source_value": raw_license,
                    "title": record.get("title") if isinstance(record, dict) else None,
                    "uploader": record.get("uploader") if isinstance(record, dict) else None,
                    "attribution_required": license_code == "CC-BY",
                    "commercial_use_review_required": True,
                })
        payload = {
            "dataset": "FSD50K",
            "manifest_type": "metadata_only_no_audio",
            "commercial_use_status": "NOT_CLEARED_REQUIRES_RIGHTSHOLDER_AND_LEGAL_REVIEW",
            "noncommercial_only": bool(args.include_noncommercial),
            "counts": counts,
            "clips": clips,
            "warning": (
                "This manifest is not legal advice or a grant of rights. FSD50K documentation "
                "advises contacting the dataset authors for commercial use. Verify each clip's "
                "exact license, attribution obligations, dataset-level terms, and intended use "
                "before downloading, training, publishing, or commercial deployment."
            ),
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"output": str(args.output), "included_clips": len(clips), "counts": counts}, indent=2))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
