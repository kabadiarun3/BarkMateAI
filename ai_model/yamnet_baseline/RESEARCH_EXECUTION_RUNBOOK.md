# BarkMate research execution runbook

## Purpose

Run a small, reproducible FSD50K screening experiment and then a dog-specific pilot only when the required rights and permissions exist. This runbook does not authorize dataset use or commercial deployment.

## Verified FSD50K format

The official FSD50K documentation describes:
- labels/dev.csv and labels/eval.csv with fname, labels, and mids; dev additionally has split (train or val).
- fname is the Freesound ID without .wav.
- labels are clip-level, multi-label, and smeared through the ontology.
- metadata/dev_clips_info_FSD50K.json and metadata/eval_clips_info_FSD50K.json are dictionaries keyed by clip ID; entries include title, description, tags, license, and uploader. The license field is read from each per-clip metadata record.
- LICENSE-DATASET contains the collection-level license.
- The official record says commercial users should contact the dataset authors.

References:
- https://zenodo.org/records/4060432
- https://fsannotator.upf.edu/fsd/release/FSD50K/
- https://huggingface.co/datasets/Fhrozen/FSD50k/blob/main/README.md

## Prepare files

Obtain the official release directly from the Zenodo record and review its terms. The dataset archive is large; do not download the full audio archive merely to build a metadata manifest.

Expected paths after extraction:

```text
FSD50K/
  FSD50K.ground_truth/
    dev.csv
    eval.csv
  FSD50K.metadata/
    dev_clips_info_FSD50K.json
    eval_clips_info_FSD50K.json
    LICENSE-DATASET
  FSD50K.dev_audio/
  FSD50K.eval_audio/
```

The official archive names the CSV folder FSD50K.ground_truth and the metadata folder FSD50K.metadata. The official dev CSV has a split column with train or val; eval.csv has no split column. The manifest writes those values as train/val and uses eval for rows from eval.csv. The required `--partition` argument validates the official CSV shape: dev must contain train/val split values, while eval must not contain a split column. Metadata records are keyed by the string Freesound ID and expose a license field. Folder names may differ in repackaged mirrors; prefer the official archive.

## Build metadata manifests

```bash
python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \
  --labels /path/to/dev.csv \
  --metadata /path/to/dev_clips_info_FSD50K.json \
  --output artifacts/fsd50k_dev_bark_manifest.json \\
  --partition dev

python ai_model/yamnet_baseline/filter_fsd50k_manifest.py \
  --labels /path/to/eval.csv \
  --metadata /path/to/eval_clips_info_FSD50K.json \
  --output artifacts/fsd50k_eval_bark_manifest.json \\
  --partition eval
```

Review the JSON counts, per-clip license source values, train/val/eval split values, and missing metadata count. The manifest filter whitelists CC0 and plain CC-BY license forms. It separately identifies CC-BY-NC, CC-BY-SA, CC-BY-ND, and CC Sampling+ as restricted; these are excluded from the default manifest. Unknown and custom attribution terms fail closed. A manifest is not legal clearance. The tool deliberately marks commercial use as not cleared.

## Research-only YAMNet baseline

Create an isolated environment and install:

```bash
python -m pip install -r ai_model/yamnet_baseline/requirements.txt
```

Run only on a file whose use is permitted:

```bash
python ai_model/yamnet_baseline/infer.py /path/to/approved-sample.wav --top 15
```

The output is an AudioSet Bark class score. It is not a dog-specific decision, calibrated confidence, or behavioral interpretation. The first run downloads the public YAMNet model from TensorFlow Hub.

## Build a valid evaluation table

The existing evaluator expects sample_id,dog_id,split,ground_truth,predicted.

Do not put clips from one dog or recording source in multiple splits. FSD50K's Freesound uploader split is not equivalent to dog-level independence. FSD50K labels are weak clip-level labels, not dog-bark event timestamps. Manually review a subset and document ambiguity before evaluating.

For a future dog-specific pilot:
- use explicit owner consent and clear research purpose
- collect naturally occurring sounds only
- avoid continuous/background capture
- use pseudonymous dog IDs
- include hard negatives and varied devices/environments
- obtain independent expert annotation for behavior labels
- keep the final test set locked until evaluation
- define acceptance criteria before inspecting final test results

## Release gate

No app-facing bark detection, confidence score, mood, intent, diagnosis, or translation is enabled by this experiment. Promotion requires a separate model card, rights review, representative independent evaluation, calibration review, safety review, and product approval.