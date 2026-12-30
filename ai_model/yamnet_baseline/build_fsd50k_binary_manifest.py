#!/usr/bin/env python3
"""Build a metadata-only binary Bark / non-Bark FSD50K screening manifest.

Non-Bark means only "the clip's supplied labels do not include Bark"; it is not
proof that no dog bark is audible. This is a research aid, not rights clearance.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

_FILTER_PATH = Path(__file__).with_name("filter_fsd50k_manifest.py")
_SPEC = importlib.util.spec_from_file_location("fsd50k_license_filter", _FILTER_PATH)
_FILTER = importlib.util.module_from_spec(_SPEC)
assert _SPEC.loader is not None
_SPEC.loader.exec_module(_FILTER)

DEV_SPLITS = {"train", "val"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", required=True, type=Path)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--partition", choices=("dev", "eval"), required=True)
    parser.add_argument("--include-noncommercial", action="store_true",
                        help="Include CC-BY-NC clips for noncommercial research screening only.")
    args = parser.parse_args()

    try:
        metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
        if not isinstance(metadata, dict):
            raise ValueError("Clip metadata JSON must be an object keyed by Freesound ID.")

        counts = {
            "included_cc0_or_cc_by": 0, "included_noncommercial": 0,
            "restricted_excluded": 0, "unknown_excluded": 0,
            "missing_metadata": 0, "bark_label": 0, "no_bark_label": 0,
        }
        clips = []
        seen_ids = set()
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
                if fname in seen_ids:
                    raise ValueError(f"Labels CSV line {line}: duplicate fname {fname!r}.")
                seen_ids.add(fname)

                if args.partition == "dev":
                    split = (row.get("split") or "").strip().lower()
                    if split not in DEV_SPLITS:
                        raise ValueError(
                            f"Labels CSV line {line}: dev split must be train or val; got {split!r}."
                        )
                else:
                    split = "eval"

                labels = [v.strip() for v in (row.get("labels") or "").split(",") if v.strip()]
                label = "bark" if "Bark" in labels else "no_bark"
                counts["bark_label" if label == "bark" else "no_bark_label"] += 1

                record = metadata.get(fname)
                if not isinstance(record, dict):
                    counts["missing_metadata"] += 1
                    continue
                raw_license = _FILTER.get_license(record)
                license_code = _FILTER.normalize_license(raw_license)
                if license_code in _FILTER.ALLOWED:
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
                    "dataset_split": split,
                    "audio_filename": f"{fname}.wav",
                    "binary_label": label,
                    "source_labels": labels,
                    "license_code": license_code,
                    "license_source_value": raw_license,
                    "title": record.get("title"),
                    "uploader": record.get("uploader"),
                    "attribution_required": license_code == "CC-BY",
                    "commercial_use_review_required": True,
                    "label_semantics": (
                        "FSD50K clip labels include Bark"
                        if label == "bark"
                        else "FSD50K clip labels do not include Bark; absence is not verified silence"
                    ),
                })

        payload = {
            "dataset": "FSD50K",
            "manifest_type": "metadata_only_binary_bark_screening_no_audio",
            "commercial_use_status": "NOT_CLEARED_REQUIRES_RIGHTSHOLDER_AND_LEGAL_REVIEW",
            "noncommercial_only": bool(args.include_noncommercial),
            "counts": counts,
            "clips": clips,
            "warning": (
                "This is a weak-label sound-event screening manifest, not a dog-specific ground truth set. "
                "FSD50K labels are clip-level and may be incomplete. no_bark means only that the supplied "
                "clip labels omit Bark; the audio may still contain barking. FSD50K does not provide the "
                "dog identity needed to guarantee dog-level split isolation. Do not claim dog-level "
                "generalization, commercial clearance, or product accuracy from this manifest. "
                "Verify individual licenses, attribution, dataset terms, and intended use before use."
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
