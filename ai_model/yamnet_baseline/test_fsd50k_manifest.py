import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("filter_fsd50k_manifest.py")
SPEC = importlib.util.spec_from_file_location("filter_fsd50k_manifest", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class LicenseNormalizationTests(unittest.TestCase):
    def test_cc0_url_is_allowed(self):
        self.assertEqual(
            MODULE.normalize_license("https://creativecommons.org/publicdomain/zero/1.0/"),
            "CC0",
        )

    def test_cc_by_url_is_allowed(self):
        self.assertEqual(
            MODULE.normalize_license("https://creativecommons.org/licenses/by/3.0/"),
            "CC-BY",
        )

    def test_noncommercial_is_separated(self):
        self.assertEqual(
            MODULE.normalize_license("https://creativecommons.org/licenses/by-nc/3.0/"),
            "CC-BY-NC",
        )

    def test_sampling_plus_is_separated(self):
        self.assertEqual(MODULE.normalize_license("CC Sampling+"), "CC-SAMPLING+")

    def test_unknown_license_fails_closed(self):
        self.assertEqual(MODULE.normalize_license("custom uploader terms"), "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
