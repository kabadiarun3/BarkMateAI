import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("evaluate_predictions.py")
SPEC = importlib.util.spec_from_file_location("evaluate_predictions", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class EvaluationTests(unittest.TestCase):
    def test_metrics_for_mixed_predictions(self):
        rows = [
            {"sample_id": "1", "dog_id": "a", "split": "test", "ground_truth": "bark", "predicted": "bark"},
            {"sample_id": "2", "dog_id": "b", "split": "test", "ground_truth": "no_bark", "predicted": "no_bark"},
            {"sample_id": "3", "dog_id": "c", "split": "test", "ground_truth": "bark", "predicted": "no_bark"},
            {"sample_id": "4", "dog_id": "d", "split": "test", "ground_truth": "no_bark", "predicted": "bark"},
        ]
        result = MODULE.evaluate(rows)
        self.assertEqual(result["confusion_matrix"], {
            "true_positive_bark": 1, "false_positive_bark": 1,
            "false_negative_bark": 1, "true_negative_no_bark": 1})
        self.assertEqual(result["metrics"]["precision"], 0.5)
        self.assertEqual(result["metrics"]["recall"], 0.5)
        self.assertEqual(result["metrics"]["f1"], 0.5)
        self.assertEqual(result["metrics"]["false_positive_rate"], 0.5)
        self.assertEqual(result["metrics"]["accuracy"], 0.5)

    def test_rejects_dog_split_leakage(self):
        content = "sample_id,dog_id,split,ground_truth,predicted\ns1,dog-a,train,bark,bark\ns2,dog-a,test,bark,bark\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "leak.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "split leakage"):
                MODULE.load_rows(path)

    def test_rejects_duplicate_sample_ids(self):
        content = "sample_id,dog_id,split,ground_truth,predicted\ns1,dog-a,test,bark,bark\ns1,dog-b,test,no_bark,no_bark\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicates.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate sample_id"):
                MODULE.load_rows(path)

    def test_rejects_unknown_labels(self):
        content = "sample_id,dog_id,split,ground_truth,predicted\ns1,dog-a,test,maybe,bark\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad-label.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be bark or no_bark"):
                MODULE.load_rows(path)


if __name__ == "__main__":
    unittest.main()
