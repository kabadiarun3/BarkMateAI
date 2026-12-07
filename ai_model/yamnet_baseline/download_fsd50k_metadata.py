#!/usr/bin/env python3
"""Download only FSD50K metadata and ground-truth archives from the official Zenodo record.

This utility deliberately does not download either audio archive.
"""

from __future__ import annotations

import argparse
import hashlib
import io
from pathlib import Path, PurePosixPath
import sys
import urllib.request
import zipfile

ARCHIVES = {
    "ground_truth": {
        "url": "https://zenodo.org/records/4060432/files/FSD50K.ground_truth.zip?download=1",
        "md5": "ca27382c195e37d2269c4c866dd73485",
        "max_download_bytes": 2_000_000,
        "members": {"dev.csv", "eval.csv", "vocabulary.csv"},
    },
    "metadata": {
        "url": "https://zenodo.org/records/4060432/files/FSD50K.metadata.zip?download=1",
        "md5": "b9ea0c829a411c1d42adb9da539ed237",
        "max_download_bytes": 10_000_000,
        "members": {
            "dev_clips_info_FSD50K.json",
            "eval_clips_info_FSD50K.json",
        },
    },
}
MAX_EXTRACTED_BYTES = 100_000_000


def download_archive(url: str, max_bytes: int) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "BarkMateAI-research/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Download exceeded safety limit of {max_bytes} bytes.")
    return data


def extract_allowlisted_members(
    archive_bytes: bytes, allowed_names: set[str], output_dir: Path
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    seen: set[str] = set()
    total_uncompressed = 0

    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        for info in archive.infolist():
            basename = PurePosixPath(info.filename).name
            if basename not in allowed_names:
                continue
            if basename in seen:
                raise ValueError(f"Duplicate archive member basename: {basename}")
            if info.is_dir():
                continue
            total_uncompressed += info.file_size
            if total_uncompressed > MAX_EXTRACTED_BYTES:
                raise ValueError("Selected metadata exceeds the extraction safety limit.")
            destination = output_dir / basename
            destination.write_bytes(archive.read(info))
            written.append(destination)
            seen.add(basename)

    missing = allowed_names - seen
    if missing:
        raise ValueError("Archive is missing required files: " + ", ".join(sorted(missing)))
    return written


def fetch_and_extract(name: str, output_dir: Path) -> list[Path]:
    spec = ARCHIVES[name]
    payload = download_archive(spec["url"], spec["max_download_bytes"])
    actual_md5 = hashlib.md5(payload).hexdigest()
    if actual_md5 != spec["md5"]:
        raise ValueError(
            f"{name} archive checksum mismatch: expected {spec['md5']}, got {actual_md5}"
        )
    return extract_allowlisted_members(payload, spec["members"], output_dir)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch FSD50K metadata only; audio archives are never downloaded."
    )
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/fsd50k_metadata"))
    args = parser.parse_args()

    try:
        paths = []
        for archive_name in ("ground_truth", "metadata"):
            paths.extend(fetch_and_extract(archive_name, args.output_dir))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Metadata preparation failed: {exc}", file=sys.stderr)
        return 1

    print("Prepared metadata files:")
    for path in sorted(paths):
        print(f"- {path}")
    print("No FSD50K audio archive was downloaded.")
    print("Review dataset terms and commercial-use restrictions before research use.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
