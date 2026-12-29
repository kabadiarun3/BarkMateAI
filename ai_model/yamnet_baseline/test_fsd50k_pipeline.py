"""Synthetic end-to-end test for metadata archive extraction and Bark manifests.

No network access, real dataset clips, or audio files are used.
"""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from download_fsd50k_metadata import extract_allowlisted_members

BASE = Path(__file__).parent


def make_zip(members):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, payload in members.items():
            archive.writestr(name, payload)
    return buffer.getvalue()


class FSD50KPipelineIntegrationTests(unittest.TestCase):
    def test_extracted_official_shape_metadata_builds_dev_and_eval_manifests(self):
        ground_truth = make_zip({
            "FSD50K.ground_truth/dev.csv":
                "fname,labels,mids,split\n100,Bark,/m/ barking,train\n101,Bark,/m/ barking,val\n",
            "FSD50K.ground_truth/eval.csv":
                "fname,labels,mids\n200,Bark,/m/ barking\n",
            "FSD50K.ground_truth/vocabulary.csv": "index,mid,name\n",
        })
        metadata = make_zip({
            "FSD50K.metadata/dev_clips_info_FSD50K.json": json.dumps({
                "100": {"license": "https://creativecommons.org/licenses/by/4.0/", "title": "Dev train"},
                "101": {"license": "https://creativecommons.org/publicdomain/zero/1.0/", "title": "Dev val"},
            }),
            "FSD50K.metadata/eval_clips_info_FSD50K.json": json.dumps({
                "200": {"license": "https://creativecommons.org/licenses/by/4.0/", "title": "Eval sample"},
            }),
        })

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            extracted = root / "metadata"
            extract_allowlisted_members(
                ground_truth, {"dev.csv", "eval.csv", "vocabulary.csv"}, extracted
            )
            extract_allowlisted_members(
                metadata,
                {"dev_clips_info_FSD50K.json", "eval_clips_info_FSD50K.json"},
                extracted,
            )

            cases = [
                ("dev.csv", "dev_clips_info_FSD50K.json", "dev", "dev_manifest.json",
                 ["100", "101"], ["train", "val"]),
                ("eval.csv", "eval_clips_info_FSD50K.json", "eval", "eval_manifest.json",
                 ["200"], ["eval"]),
            ]
            for labels_name, metadata_name, partition, output_name, expected_ids, expected_splits in cases:
                output = root / output_name
                result = subprocess.run(
                    [
                        sys.executable, str(BASE / "filter_fsd50k_manifest.py"),
                        "--labels", str(extracted / labels_name),
                        "--metadata", str(extracted / metadata_name),
                        "--output", str(output),
                        "--partition", partition,
                    ],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                manifest = json.loads(output.read_text(encoding="utf-8"))
                self.assertEqual(
                    [clip["sample_id"] for clip in manifest["clips"]], expected_ids
                )
                self.assertEqual(
                    [clip["dataset_split"] for clip in manifest["clips"]], expected_splits
                )
                self.assertEqual(
                    manifest["commercial_use_status"],
                    "NOT_CLEARED_REQUIRES_RIGHTSHOLDER_AND_LEGAL_REVIEW",
                )
                self.assertEqual(manifest["manifest_type"], "metadata_only_no_audio")


if __name__ == "__main__":
    unittest.main()
