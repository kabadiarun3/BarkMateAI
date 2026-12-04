# BarkMate AI — Audio Data & Model Protocol

**Status:** Research and design only. No user recordings are collected or uploaded by this protocol.

## 1. First product milestone

Build a binary audio-event detector:

- `bark_present`: a dog bark is audible in the analyzed window.
- `no_bark_detected`: no dog bark is detected in the analyzed window.
- `uncertain`: the model cannot make a sufficiently reliable decision.

This is an audio-event result, not a translation of what a dog is saying and not a diagnosis of emotion, intent, or behavior.

## 2. Candidate public datasets

| Dataset | Useful evidence | Limitations and handling |
|---|---|---|
| FSD50K | 51,197 human-labeled Freesound clips; includes a Bark class (536 clips on the dataset explorer). Good first candidate for bark examples and environmental negatives. | Each clip has its own license. Exclude CC-BY-NC and CC Sampling+ material from any commercial training pipeline unless separately cleared. Preserve attribution and license metadata. |
| ESC-50 | Small environmental-sound benchmark with a Dog class; useful for a quick baseline and reproducible sanity check. | Only 40 examples per class; dataset is CC BY-NC 3.0 overall. Do not use the full dataset for commercial training without a suitable separate permission. |
| AudioSet | Large ontology and labeled segments; Bark class lists 2,632 video segments (7.3 hours). Useful for taxonomy and possible research/evaluation leads. | Labels refer to YouTube segments; access to the original audio is not the same as a downloadable open audio corpus. Check platform terms and source rights before use. |

Dataset pages and license notes are listed in the project research references below. License eligibility must be checked per asset, not inferred from the dataset name alone.

## 3. Candidate model baseline

**YAMNet** is the first baseline to evaluate. It is a pretrained audio-event model with 521 AudioSet classes. Its AudioSet-derived class vocabulary includes sound events relevant to dog/bark detection. It can provide a baseline score, but it is not a BarkMate model and its score must not be presented as a calibrated probability.

Evaluation steps:

1. Inspect the exact class-map entry/entries for Bark and Dog in the downloaded model assets.
2. Run a reproducible inference test on a small, license-cleared sample from positive and negative clips.
3. Measure false positives from door knocks, coughs, speech, music, other animal sounds, and noisy outdoor audio.
4. Compare YAMNet's baseline against a small fine-tuned classifier only after a properly licensed and labeled training set exists.
5. Evaluate mobile runtime, latency, battery use, and model size before choosing an on-device deployment format.

## 4. Labeling protocol for future recordings

For each recording, store separate fields for:

- recording ID (random, non-identifying)
- consent status and consent timestamp
- dog ID (random pseudonymous ID; never the owner's name)
- recording sample rate, duration, channel count, and device category
- recording context supplied by the owner (optional; e.g. visitor, play, alone, outdoor sound)
- bark presence label: yes / no / uncertain
- annotator ID (pseudonymous), annotation timestamp, and annotation notes
- source/license and permitted-use scope

Do not convert owner context into an objective emotion label. If behavior interpretation is later studied, it requires a separate expert annotation protocol and validation.

## 5. Recording and privacy safeguards

- Collect only after an explicit, informed opt-in that explains purpose, storage, access, retention, deletion, and whether recordings may be used for model development.
- Do not record people or private conversations intentionally. Provide a way to stop recording and delete an upload.
- Never provoke, frighten, isolate, or otherwise distress a dog to obtain samples.
- Do not collect customer recordings in the current Render Free demo backend. Its local storage is ephemeral and is not an appropriate dataset store.
- Before collection begins, provision durable private object storage, access controls, encryption, retention/deletion workflows, and an auditable consent record.
- Keep raw audio separate from account identity and owner-provided context. Restrict access to authorized reviewers.

## 6. Evaluation and release gates

Use dog-level and source-level separation so clips from the same dog or original source cannot leak across train and test splits. Keep a locked, independently sourced test set.

Report at minimum:

- precision, recall, F1, and confusion matrix
- false-positive rate on realistic non-bark audio
- performance by device, environment, distance, and relevant dog groups where sample sizes permit
- confidence calibration and an explicit uncertain/reject threshold
- latency and resource use on supported Android devices

Do not publish a numeric accuracy claim or expose a confidence score until the test design, sample size, and results support it. A model release requires review of dataset rights, reproducibility, privacy safeguards, and failure cases.

## 7. Research references

- FSD50K dataset explorer: https://fsannotator.upf.edu/fsd/release/FSD50K/
- FSD50K paper: https://doi.org/10.1109/TASLP.2021.3133208
- ESC-50 official repository and license: https://github.com/karolpiczak/ESC-50
- AudioSet ontology: https://research.google.com/audioset/ontology/index.html
- AudioSet Bark class: https://research.google.com/audioset/dataset/bark.html
- AudioSet download and license information: https://research.google.com/audioset/download.html
- TensorFlow YAMNet tutorial: https://www.tensorflow.org/hub/tutorials/yamnet

## 8. Current decision

Proceed with a **YAMNet baseline investigation** and a **license-filtered FSD50K sample plan**. Do not start user recording collection or train a production model until durable storage, consent, and license review are in place.
