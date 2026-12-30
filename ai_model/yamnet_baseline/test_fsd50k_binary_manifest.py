import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("build_fsd50k_binary_manifest.py")


class BinaryManifestTests(unittest.TestCase):
    def run_builder(self, root: Path, rows, metadata, partition="dev", columns=None):
        labels = root / "labels.csv"
        meta = root / "metadata.json"
        output = root / "manifest.json"
        columns = columns or (["fname", "labels", "split"] if partition == "dev" else ["fname", "labels"])
        with labels.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        meta.write_text(json.dumps(metadata), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--labels", str(labels), "--metadata", str(meta),
             "--output", str(output), "--partition", partition],
            capture_output=True, text=True, check=False,
        )
        return result, output

    def test_builds_binary_labels_and_preserves_official_dev_splits(self):
        with tempfile.TemporaryDirectory() as d:
            result, output = self.run_builder(
                Path(d),
                [
                    {"fname": "1", "labels": "Bark,Domestic_animals", "split": "train"},
                    {"fname": "2", "labels": "Speech,Music", "split": "val"},
                ],
                {
                    "1": {"license": "https://creativecommons.org/licenses/by/4.0/"},
                    "2": {"license": "https://creativecommons.org/publicdomain/zero/1.0/"},
                },
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual([x["binary_label"] for x in data["clips"]], ["bark", "no_bark"])
            self.assertEqual([x["dataset_split"] for x in data["clips"]], ["train", "val"])
            self.assertIn("absence is not verified silence", data["clips"][1]["label_semantics"])
            self.assertIn("NOT_CLEARED", data["commercial_use_status"])

    def test_restrictive_and_unknown_licenses_are_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            result, output = self.run_builder(
                Path(d), [{"fname": "1", "labels": "Bark", "split": "train"},
                          {"fname": "2", "labels": "Speech", "split": "val"}],
                {"1": {"license": "CC BY-SA 4.0"}, "2": {"license": "unknown"}},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data["clips"], [])
            self.assertEqual(data["counts"]["restricted_excluded"], 1)
            self.assertEqual(data["counts"]["unknown_excluded"], 1)

    def test_dev_split_validation_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            result, _ = self.run_builder(
                Path(d), [{"fname": "1", "labels": "Bark", "split": "test"}],
                {"1": {"license": "CC0"}},
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("dev split must be train or val", result.stderr)

    def test_duplicate_ids_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [{"fname": "1", "labels": "Bark", "split": "train"},
                    {"fname": "1", "labels": "Speech", "split": "val"}]
            result, _ = self.run_builder(Path(d), rows, {"1": {"license": "CC0"}})
            self.assertEqual(result.returncode, 2)
            self.assertIn("duplicate fname", result.stderr)

    def test_eval_partition_is_marked_eval(self):
        with tempfile.TemporaryDirectory() as d:
            result, output = self.run_builder(
                Path(d), [{"fname": "1", "labels": "Bark"}],
                {"1": {"license": "CC0"}}, partition="eval",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data["clips"][0]["dataset_split"], "eval")


if __name__ == "__main__":
    unittest.main()
