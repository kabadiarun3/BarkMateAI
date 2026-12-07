"""Tests for the metadata-only FSD50K archive utility."""

import io
from pathlib import Path
import tempfile
import unittest
import zipfile

from download_fsd50k_metadata import extract_allowlisted_members


class MetadataArchiveTests(unittest.TestCase):
    def make_zip(self, members):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name, payload in members.items():
                archive.writestr(name, payload)
        return buffer.getvalue()

    def test_extracts_only_allowlisted_files_by_basename(self):
        archive = self.make_zip({
            "FSD50K.ground_truth/dev.csv": "fname,labels\n1,Bark\n",
            "FSD50K.ground_truth/eval.csv": "fname,labels\n2,Bark\n",
            "FSD50K.ground_truth/vocabulary.csv": "index,mid,name\n",
            "unrelated/large-audio-list.txt": "not selected",
        })
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            paths = extract_allowlisted_members(
                archive, {"dev.csv", "eval.csv", "vocabulary.csv"}, output
            )
            self.assertEqual({path.name for path in paths}, {
                "dev.csv", "eval.csv", "vocabulary.csv"
            })
            self.assertFalse((output / "large-audio-list.txt").exists())

    def test_missing_required_member_fails(self):
        archive = self.make_zip({"dev.csv": "fname,labels\n"})
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "missing required files"):
                extract_allowlisted_members(
                    archive, {"dev.csv", "eval.csv"}, Path(directory)
                )

    def test_duplicate_basenames_fail_closed(self):
        archive = self.make_zip({
            "one/dev.csv": "first",
            "two/dev.csv": "second",
        })
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "Duplicate archive member"):
                extract_allowlisted_members(
                    archive, {"dev.csv"}, Path(directory)
                )


if __name__ == "__main__":
    unittest.main()
