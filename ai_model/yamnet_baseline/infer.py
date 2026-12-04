#!/usr/bin/env python3
"""Experimental YAMNet score inspection for a single WAV file.

This is a research utility, not a production BarkMate classifier. Scores are
model outputs, not calibrated probabilities or claims about a dog's intent.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

TARGET_SAMPLE_RATE = 16_000


def load_audio(path: Path) -> np.ndarray:
    audio, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    if audio.size == 0:
        raise ValueError("Audio file is empty.")
    audio = np.mean(audio, axis=1)

    if sample_rate != TARGET_SAMPLE_RATE:
        divisor = math.gcd(int(sample_rate), TARGET_SAMPLE_RATE)
        audio = resample_poly(
            audio,
            TARGET_SAMPLE_RATE // divisor,
            int(sample_rate) // divisor,
        ).astype(np.float32)

    return np.clip(audio, -1.0, 1.0).astype(np.float32)


def read_class_names(tf, class_map_path: str) -> dict[int, str]:
    with tf.io.gfile.GFile(class_map_path) as handle:
        rows = csv.DictReader(handle)
        return {int(row["index"]): row["display_name"] for row in rows}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect YAMNet's AudioSet class scores for a WAV file."
    )
    parser.add_argument("wav", type=Path, help="Path to a WAV audio file")
    parser.add_argument("--top", type=int, default=10, help="Number of top classes")
    parser.add_argument("--output", type=Path, help="Optional path to save the full JSON result")
    args = parser.parse_args()

    if not args.wav.is_file():
        parser.error(f"File does not exist: {args.wav}")
    if args.top < 1:
        parser.error("--top must be at least 1")

    try:
        import tensorflow as tf
        import tensorflow_hub as hub
    except ImportError as exc:
        print(
            "Missing optional research dependencies. Install "
            "ai_model/yamnet_baseline/requirements.txt first.",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc

    waveform = load_audio(args.wav)
    minimum_samples = 15_600  # 0.975 seconds at 16 kHz
    if len(waveform) < minimum_samples:
        parser.error(
            "Audio must be at least 0.975 seconds long for the first YAMNet frame; "
            f"received {len(waveform) / TARGET_SAMPLE_RATE:.3f} seconds."
        )

    model = hub.load("https://tfhub.dev/google/yamnet/1")
    frame_scores, _embeddings, _spectrogram = model(
        tf.convert_to_tensor(waveform, dtype=tf.float32)
    )
    scores = frame_scores.numpy()
    class_names = read_class_names(tf, model.class_map_path())

    if scores.ndim != 2 or scores.shape[0] == 0:
        raise RuntimeError("YAMNet returned no frame scores.")

    mean_scores = np.mean(scores, axis=0)
    peak_scores = np.max(scores, axis=0)
    bark_indices = [
        index for index, name in class_names.items()
        if name.strip().casefold() == "bark"
    ]

    top_indices = np.argsort(mean_scores)[::-1][: args.top]
    result = {
        "file": args.wav.name,
        "model": "google/yamnet/1",
        "sample_rate_hz": TARGET_SAMPLE_RATE,
        "duration_seconds": round(len(waveform) / TARGET_SAMPLE_RATE, 3),
        "frames_scored": int(scores.shape[0]),
        "warning": (
            "Experimental YAMNet scores only; not calibrated probabilities, "
            "not a validated BarkMate prediction, and not an interpretation "
            "of dog emotion or intent."
        ),
        "bark_class_found": bool(bark_indices),
        "bark_mean_frame_score": (
            round(float(mean_scores[bark_indices[0]]), 6)
            if bark_indices else None
        ),
        "bark_peak_frame_score": (
            round(float(peak_scores[bark_indices[0]]), 6)
            if bark_indices else None
        ),
        "top_classes_by_mean_frame_score": [
            {
                "class": class_names.get(int(index), f"class_{index}"),
                "mean_frame_score": round(float(mean_scores[index]), 6),
                "peak_frame_score": round(float(peak_scores[index]), 6),
            }
            for index in top_indices
        ],
    }
    rendered = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
