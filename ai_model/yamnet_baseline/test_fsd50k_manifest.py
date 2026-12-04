import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("filter_fsd50k_manifest.py")
SPEC = importlib.util.spec_from_file_location("filter_fsd50k_manifest", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class LicenseNormalizationTests(unittest.TestCase):
    def test_cc0_url_is_allowed(self):
        self.assertEqual(MODULE.normalize_license("https://creativecommons.org/publicdomain/zero/1.0/"), "CC0")

    def test_cc_by_url_is_allowed(self):
        self.assertEqual(MODULE.normalize_license("https://creativecommons.org/licenses/by/3.0/"), "CC-BY")

    def test_human_readable_cc_by_value_is_recognized(self):
        self.assertEqual(MODULE.normalize_license("CC BY 3.0"), "CC-BY")

    def test_noncommercial_is_separated(self):
        self.assertEqual(MODULE.normalize_license("https://creativecommons.org/licenses/by-nc/3.0/"), "CC-BY-NC")

    def test_sampling_plus_is_separated(self):
        self.assertEqual(MODULE.normalize_license("CC Sampling+"), "CC-SAMPLING+")


    def test_sharealike_is_not_misclassified_as_plain_cc_by(self):
        self.assertEqual(MODULE.normalize_license("CC BY-SA 4.0"), "CC-BY-SA")
        self.assertEqual(MODULE.normalize_license(
            "https://creativecommons.org/licenses/by-sa/4.0/"), "CC-BY-SA")

    def test_no_derivatives_is_not_misclassified_as_plain_cc_by(self):
        self.assertEqual(MODULE.normalize_license("CC BY-ND 4.0"), "CC-BY-ND")
        self.assertEqual(MODULE.normalize_license(
            "https://creativecommons.org/licenses/by-nd/4.0/"), "CC-BY-ND")

    def test_noncommercial_sharealike_is_restricted(self):
        self.assertEqual(MODULE.normalize_license("CC BY-NC-SA 4.0"), "CC-BY-NC")

    def test_custom_attribution_terms_fail_closed(self):
        self.assertEqual(MODULE.normalize_license("Attribution-Other"), "UNKNOWN")

    def test_plain_cc_by_url_still_recognized(self):
        self.assertEqual(MODULE.normalize_license(
            "https://creativecommons.org/licenses/by/4.0/"), "CC-BY")

    def test_unknown_license_fails_closed(self):
        self.assertEqual(MODULE.normalize_license("custom uploader terms"), "UNKNOWN")


class ManifestCliTests(unittest.TestCase):
    def run_manifest(self, root: Path, columns: list[str], row: dict[str, str],
                     partition: str = "dev"):
        labels = root / "labels.csv"
        metadata = root / "metadata.json"
        output = root / "manifest.json"
        with labels.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerow(row)
        metadata.write_text(json.dumps({
            "100": {"license": "https://creativecommons.org/licenses/by/4.0/",
                    "title": "Dog bark", "uploader": "sample"}
        }), encoding="utf-8")
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, str(MODULE_PATH), "--labels", str(labels),
             "--metadata", str(metadata), "--output", str(output),
             "--partition", partition],
            capture_output=True, text=True, check=False,
        )
        return result, output

    def test_manifest_never_claims_commercial_clearance(self):
        with tempfile.TemporaryDirectory() as directory:
            result, output = self.run_manifest(
                Path(directory), ["fname", "labels", "split"],
                {"fname": "100", "labels": "Bark,Domestic_animals", "split": "train"})
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["commercial_use_status"],
                             "NOT_CLEARED_REQUIRES_RIGHTSHOLDER_AND_LEGAL_REVIEW")
            self.assertTrue(payload["clips"][0]["commercial_use_review_required"])
            self.assertEqual(payload["clips"][0]["license_code"], "CC-BY")
            self.assertEqual(payload["clips"][0]["dataset_split"], "train")

    def test_invalid_or_missing_dev_split_fails_closed(self):
        for split in ("", "validation", "test", "unknown"):
            with self.subTest(split=split), tempfile.TemporaryDirectory() as directory:
                result, _ = self.run_manifest(
                    Path(directory), ["fname", "labels", "split"],
                    {"fname": "100", "labels": "Bark", "split": split})
                self.assertEqual(result.returncode, 2)
                self.assertIn("dev split must be train or val", result.stderr)

    def test_dev_partition_requires_split_column(self):
        with tempfile.TemporaryDirectory() as directory:
            result, _ = self.run_manifest(
                Path(directory), ["fname", "labels"],
                {"fname": "100", "labels": "Bark"}, partition="dev")
            self.assertEqual(result.returncode, 2)
            self.assertIn("dev CSV must contain a split column", result.stderr)

    def test_eval_csv_without_split_column_is_marked_eval(self):
        with tempfile.TemporaryDirectory() as directory:
            result, output = self.run_manifest(
                Path(directory), ["fname", "labels"],
                {"fname": "100", "labels": "Bark"}, partition="eval")
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["clips"][0]["dataset_split"], "eval")

    def test_eval_partition_rejects_split_column(self):
        with tempfile.TemporaryDirectory() as directory:
            result, _ = self.run_manifest(
                Path(directory), ["fname", "labels", "split"],
                {"fname": "100", "labels": "Bark", "split": "train"}, partition="eval")
            self.assertEqual(result.returncode, 2)
            self.assertIn("eval CSV must not contain a split column", result.stderr)


    def test_manifest_excludes_restrictive_and_unknown_licenses(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            labels = root / "labels.csv"
            metadata = root / "metadata.json"
            output = root / "manifest.json"
            rows = [
                {"fname": "100", "labels": "Bark", "split": "train"},
                {"fname": "101", "labels": "Bark", "split": "train"},
                {"fname": "102", "labels": "Bark", "split": "val"},
                {"fname": "103", "labels": "Bark", "split": "val"},
                {"fname": "104", "labels": "Bark", "split": "val"},
            ]
            with labels.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["fname", "labels", "split"])
                writer.writeheader()
                writer.writerows(rows)
            metadata.write_text(json.dumps({
                "100": {"license": "https://creativecommons.org/licenses/by/4.0/"},
                "101": {"license": "https://creativecommons.org/licenses/by-sa/4.0/"},
                "102": {"license": "https://creativecommons.org/licenses/by-nd/4.0/"},
                "103": {"license": "https://creativecommons.org/licenses/by-nc-sa/4.0/"},
                "104": {"license": "Attribution-Other"},
            }), encoding="utf-8")
            import subprocess
            import sys
            result = subprocess.run(
                [sys.executable, str(MODULE_PATH), "--labels", str(labels),
                 "--metadata", str(metadata), "--output", str(output),
                 "--partition", "dev"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual([clip["sample_id"] for clip in payload["clips"]], ["100"])
            self.assertEqual(payload["counts"]["included_cc0_or_cc_by"], 1)
            self.assertEqual(payload["counts"]["restricted_excluded"], 3)
            self.assertEqual(payload["counts"]["unknown_excluded"], 1)

    def test_missing_filename_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            result, _ = self.run_manifest(
                Path(directory), ["fname", "labels", "split"],
                {"fname": "", "labels": "Bark", "split": "train"})
            self.assertEqual(result.returncode, 2)
            self.assertIn("fname is required", result.stderr)


if __name__ == "__main__":
    unittest.main()
