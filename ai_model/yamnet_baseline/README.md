# YAMNet baseline score inspector

This is the first reproducible model experiment for BarkMate AI. It runs Google's
pretrained YAMNet model against a local WAV file and reports the model's frame
scores for the AudioSet `Bark` class, if present in the downloaded class map.

**It does not decide that a dog is barking.** The values are not calibrated
probabilities, there is no validated threshold, and this utility does not infer
emotion, intent, or the reason for barking. Treat it as a score-inspection tool
for research only.

## Environment

Use a clean Python 3.10 environment. Install the optional dependencies:

```bash
python -m pip install -r ai_model/yamnet_baseline/requirements.txt
```

The first run downloads YAMNet from TensorFlow Hub and therefore requires
internet access.

## Run

```bash
python ai_model/yamnet_baseline/infer.py path/to/consented-or-license-cleared-sample.wav
```

Optional number of ranked classes:

```bash
python ai_model/yamnet_baseline/infer.py sample.wav --top 15
```

Input is decoded as WAV, converted to mono, resampled to 16 kHz, and clipped to
the expected floating-point audio range. Files shorter than 0.975 seconds are
rejected because YAMNet needs at least 975 ms to produce its first frame.
Preserve the original source file and its license/consent metadata separately.

## Experiment checklist

- Use only samples whose individual license permits the intended research use.
- Start with a small hand-reviewed positive/negative sample; do not assume every
  dataset tag is complete or error-free.
- Include hard negatives: speech, music, knocks, coughs, other animals, and
  outdoor noise.
- Keep recordings from the same dog and source out of both train and test splits.
- Record model version, source ID, license, preprocessing, and output scores.
- Do not tune and report performance on the same evaluation clips.
- Do not expose a confidence percentage or ship a user-facing prediction until
  an independently evaluated threshold and calibration procedure are approved.

## Why YAMNet first?

TensorFlow's official tutorial describes YAMNet as a 521-class AudioSet sound
event model and documents its TensorFlow Hub loading and class-map interface.
It is a practical baseline to inspect before committing to custom model training.
It is not specifically validated for BarkMate's target users, devices, or
recording environments.

References:
- https://www.tensorflow.org/hub/tutorials/yamnet
- https://research.google.com/audioset/dataset/bark.html
- https://fsannotator.upf.edu/fsd/release/FSD50K/

Dataset note: FSD50K has per-clip Creative Commons licenses. Check each clip's
metadata and exclude clips whose terms do not permit the intended use. Dataset
availability does not grant blanket commercial rights.

## Validate the evaluation utility

Run the standard-library unit tests (no TensorFlow installation required):

```bash
python -m unittest discover -s ai_model/yamnet_baseline -p "test_*.py" -v
```

Run the example metrics calculation:

```bash
python ai_model/yamnet_baseline/evaluate_predictions.py ai_model/yamnet_baseline/evaluation_template.csv --split test
```

The included CSV is a **synthetic software test fixture**, not real dog audio
or model performance data. A GitHub Actions workflow runs these checks whenever
the baseline experiment files change.

## Build a license-filtered FSD50K Bark manifest

After obtaining the official FSD50K metadata files and reviewing their terms,
run the metadata-only manifest builder:

```bash
python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \
  --labels /path/to/FSD50K.ground_truth/labels/dev.csv \
  --metadata /path/to/dev_clips_info_FSD50K.json \
  --output ./artifacts/fsd50k_bark_manifest.json
```

The builder selects rows carrying the exact `Bark` label, matches the
per-clip metadata, includes only recognized CC0 and CC-BY license entries by
default, and excludes unknown/restrictive terms. It creates a metadata manifest
only; it does not fetch audio. CC-BY clips require attribution. This automated
filter is a conservative screening aid, not legal advice or proof that a clip
is cleared for a particular commercial use. Manually verify the exact terms
and the dataset-level terms before using any clip.

The optional `--include-noncommercial` flag is for a separately restricted
noncommercial research workflow only. Never include those clips in a commercial
training or deployment pipeline.
