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
python ai_model/yamnet_baseline/infer.py path/to/consented-or-license-cleared-sample.wav --output artifacts/sample_scores.json
```

The full JSON result is printed to the terminal and, when `--output` is supplied, saved to the specified path for review and reproducibility. The output records the YAMNet model identifier and remains an experimental score report, not a validated prediction.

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

## Dataset and licensing cautions

FSD50K contains 51,197 human-labelled sound clips. Its labels are clip-level
and can be incomplete in the development set. Each clip has its own Creative
Commons license (CC0, CC-BY, CC-BY-NC, or CC Sampling+), while the dataset as a
curated collection has separate terms. The dataset documentation and Soundata
reference advise contacting the dataset authors for commercial use.

Therefore, the manifest builder below is only a conservative metadata screen.
It does **not** establish commercial clearance, and CC0/CC-BY at clip level
must not be interpreted as automatic approval to use the dataset in a
commercial product. Obtain appropriate rights-holder/legal review before any
commercial training or deployment.

## Validate the evaluation utility

Run the manifest/evaluation unit tests plus the audio preprocessing tests (no TensorFlow model download is required):

```bash
python -m unittest discover -s ai_model/yamnet_baseline -p "test_*.py" -v
```

Run the example metrics calculation:

```bash
python ai_model/yamnet_baseline/evaluate_predictions.py ai_model/yamnet_baseline/evaluation_template.csv --split test
```

The included CSV is a **synthetic software test fixture**, not real dog audio
or model performance data. The audio preprocessing tests generate temporary
synthetic WAV files to check mono conversion, resampling, clipping, and empty
file rejection. A GitHub Actions workflow runs these checks whenever the
baseline experiment files change.

## Download only the official metadata (no audio)

The official Zenodo record provides the ground-truth archive (about 335 kB) and
metadata archive (about 6.7 MB) separately from the much larger audio archives.
The helper below downloads only those two small archives, verifies their
published MD5 checksums, and extracts only the required CSV/JSON files. It
never downloads audio files.

```bash
python ai_model/yamnet_baseline/download_fsd50k_metadata.py \\
  --output-dir ./artifacts/fsd50k_metadata
```

Then build the development and evaluation manifests separately:

```bash
python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \\
  --labels ./artifacts/fsd50k_metadata/dev.csv \\
  --metadata ./artifacts/fsd50k_metadata/dev_clips_info_FSD50K.json \\
  --output ./artifacts/fsd50k_metadata/dev_bark_manifest.json \\
  --partition dev

python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \\
  --labels ./artifacts/fsd50k_metadata/eval.csv \\
  --metadata ./artifacts/fsd50k_metadata/eval_clips_info_FSD50K.json \\
  --output ./artifacts/fsd50k_metadata/eval_bark_manifest.json \\
  --partition eval
```

The helper's checksum checks establish archive integrity, not permission to use
a clip. The manifest filter remains conservative, and the dataset authors
explicitly request contact for commercial use. Do not treat this metadata-only
step as commercial clearance or as evidence of model performance.

## Build a metadata-only FSD50K Bark manifest

After obtaining the official FSD50K metadata files and reviewing their terms,
run:

```bash
python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \\
  --labels /path/to/FSD50K.ground_truth/labels/dev.csv \\
  --metadata /path/to/dev_clips_info_FSD50K.json \\
  --output ./artifacts/fsd50k_bark_manifest.json \\
  --partition dev
```

Pass `--partition dev` for `dev.csv` or `--partition eval` for `eval.csv`; the builder validates the corresponding split-column structure. It selects rows carrying the exact `Bark` label, matches per-clip
metadata, includes recognized CC0 and plain CC-BY entries by default, and excludes
unknown, noncommercial, share-alike, no-derivatives, and Sampling+ terms. It creates a metadata manifest only; it does not
fetch audio. CC-BY clips require attribution. The optional
`--include-noncommercial` flag creates a separate noncommercial-research
screening manifest for CC-BY-NC clips. Do not use those clips in a commercial
training or deployment pipeline.

Every generated manifest explicitly marks commercial use as **not cleared**.
This automated filter is not legal advice and is not a substitute for
permission from the relevant rights holders or review of the dataset terms.


## Build a binary Bark / non-Bark screening manifest

The positive-only manifest above is useful for inspecting Bark-labelled clips,
but it is not enough to define a binary training set. The separate
`build_fsd50k_binary_manifest.py` utility includes eligible metadata rows
with and without the exact `Bark` tag, preserves the official dev train/val
split, and marks eval rows as eval:

```bash
python ai_model/yamnet_baseline/build_fsd50k_binary_manifest.py \\
  --labels ./artifacts/fsd50k_metadata/dev.csv \\
  --metadata ./artifacts/fsd50k_metadata/dev_clips_info_FSD50K.json \\
  --output ./artifacts/fsd50k_metadata/dev_binary_manifest.json \\
  --partition dev

python ai_model/yamnet_baseline/build_fsd50k_binary_manifest.py \\
  --labels ./artifacts/fsd50k_metadata/eval.csv \\
  --metadata ./artifacts/fsd50k_metadata/eval_clips_info_FSD50K.json \\
  --output ./artifacts/fsd50k_metadata/eval_binary_manifest.json \\
  --partition eval
```

Important: `no_bark` means only that the supplied FSD50K clip labels omit
Bark. It does not prove the audio contains no barking; labels may be incomplete.
FSD50K also does not provide dog identities for dog-level split isolation.
This is weak-label environmental sound research, not dog-specific validation.
The script downloads no audio and retains the same conservative license screen.
