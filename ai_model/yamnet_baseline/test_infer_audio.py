"""Dependency-light tests for WAV decoding and preprocessing."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from infer import TARGET_SAMPLE_RATE, load_audio, main


class LoadAudioTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)

    def test_stereo_audio_is_mixed_to_mono(self):
        path = self.root / "stereo.wav"
        left = np.full(16_000, 0.2, dtype=np.float32)
        right = np.full(16_000, 0.4, dtype=np.float32)
        sf.write(path, np.column_stack((left, right)), TARGET_SAMPLE_RATE)

        audio = load_audio(path)

        self.assertEqual(audio.ndim, 1)
        self.assertEqual(len(audio), 16_000)
        self.assertTrue(np.allclose(audio, 0.3, atol=1e-4))

    def test_audio_is_resampled_to_16khz(self):
        path = self.root / "8khz.wav"
        sf.write(path, np.zeros(8_000, dtype=np.float32), 8_000)

        audio = load_audio(path)

        self.assertEqual(len(audio), 16_000)
        self.assertEqual(audio.dtype, np.float32)

    def test_samples_are_clipped_to_expected_range(self):
        path = self.root / "clipped.wav"
        sf.write(path, np.array([-1.2, -0.5, 0.5, 1.2], dtype=np.float32), TARGET_SAMPLE_RATE, subtype="FLOAT")

        audio = load_audio(path)

        self.assertGreaterEqual(float(np.min(audio)), -1.0)
        self.assertLessEqual(float(np.max(audio)), 1.0)

    def test_empty_wav_is_rejected(self):
        path = self.root / "empty.wav"
        sf.write(path, np.empty((0,), dtype=np.float32), TARGET_SAMPLE_RATE)

        with self.assertRaisesRegex(ValueError, "Audio file is empty"):
            load_audio(path)

    def test_short_audio_is_rejected_before_tensorflow_is_required(self):
        path = self.root / "short.wav"
        sf.write(path, np.zeros(8_000, dtype=np.float32), TARGET_SAMPLE_RATE)
        stderr = StringIO()

        with patch("sys.argv", ["infer.py", str(path)]), redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as raised:
                main()

        self.assertEqual(raised.exception.code, 2)
        self.assertIn("at least 0.975 seconds", stderr.getvalue())
        self.assertNotIn("Missing optional research dependencies", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
