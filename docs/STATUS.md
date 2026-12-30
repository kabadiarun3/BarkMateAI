# Delivery status — December 2026

## Verified implementation

- [x] Expo / React Native Android dog profile and recording-upload flow
- [x] Owner-observed context feedback UI
- [x] FastAPI health, audio upload, and feedback endpoints
- [x] Honest demo-only audio response (no invented confidence or translation)
- [x] Audio uploads are read in bounded chunks and rejected above 20 MB
- [x] ASGI request-body limit rejects oversized multipart uploads before endpoint parsing
- [x] Backend CI tests cover early request-body rejection
- [x] Audio dog-name and breed form fields have length limits
- [x] Backend CI import path repaired; latest backend GitHub Actions run passed
- [x] Render service deployed and HTTPS health endpoint previously verified
- [x] EAS Android APK preview build completed successfully (workflow run #3)
- [x] APK installed and recording/upload/feedback flow tested on a physical Android device
- [x] YAMNet score-inspection script and pinned research dependencies added
- [x] YAMNet inference can save reproducible JSON score reports
- [x] Model research CI compiles all research Python utilities before tests
- [x] Dog-level split-aware evaluation utility and synthetic test fixture added
- [x] Model-evaluation GitHub Actions workflow; latest run verified successful
- [x] FSD50K metadata-only license screening utility and unit tests
- [x] End-to-end manifest test verifies restrictive and unknown licenses are excluded
- [x] FSD50K manifest rejects missing/invalid dev split values and distinguishes eval.csv by its missing split column
- [x] FSD50K manifest now explicitly marks commercial use as NOT CLEARED
- [x] Product direction / competitive benchmark documented
- [x] Product requirements, welfare, privacy, model-evaluation, and release gates documented
- [x] Evidence-gated model card template and consented-audio research intake checklist added

## Not yet complete

- [ ] Actual FSD50K archive metadata processed end-to-end in this environment
- [ ] FSD50K license manifest independently checked against the downloaded official metadata files
- [ ] Real YAMNet inference run on permission-cleared dog audio
- [ ] Dog-specific bark detector trained and independently evaluated
- [ ] Calibrated threshold and representative device/environment evaluation
- [ ] Durable production database, authentication, encryption, retention/deletion, and privacy controls
- [ ] Production monitoring, backup/restore, rate limits, and abuse controls
- [ ] Public alpha / production release
- [ ] iOS build and device test
- [ ] Any validated two-way dog-directed interaction

## Important limitations

The Android application and API are a working demo, not a production service. The API's analysis mode remains demo-only. Render Free ephemeral storage is unsuitable for customer recordings or durable feedback. The ASGI request-body cap and bounded upload read reduce oversized-upload exposure, but are not a substitute for production edge-level request-size limits, authentication, rate limiting, or durable storage. YAMNet score inspection is not a validated dog-bark detector. No model accuracy, emotion inference, or dog-language translation is claimed.

Do not collect customer audio or launch paid AI features until the data rights, model evaluation, privacy, and production infrastructure gates above are met.


### Audio preprocessing test coverage (December 7, 2026)

- Added automated WAV preprocessing tests for stereo-to-mono conversion, 8 kHz to 16 kHz resampling, clipping to the expected sample range, and empty-file rejection.
- Added the required NumPy, SciPy, and SoundFile test dependencies to model-evaluation CI; TensorFlow/YAMNet is not downloaded by these tests.
- Verified GitHub Actions run #38 succeeded: https://github.com/kabadiarun3/BarkMateAI/actions/runs/47854637772.
- These tests validate input preprocessing only. They do not establish YAMNet inference correctness or BarkMate model accuracy.


### FSD50K metadata-only acquisition helper (December 7, 2026)

- Added `download_fsd50k_metadata.py` to fetch only the official Zenodo ground-truth and metadata ZIPs, verify their published MD5 checksums, and extract a strict allowlist of CSV/JSON files. The script does not request either audio archive.
- Added tests for allowlisted extraction, missing members, and duplicate basenames.
- Official record lists the ground-truth archive at 334.7 kB and metadata archive at 6.7 MB, separately from the 24.7 GB development audio archive. Commercial-use permission remains a separate rights-holder/legal question.
- CI compiles the downloader and runs its tests. Metadata has not yet been downloaded into this repository; the helper is committed for a controlled local run.


### FSD50K pipeline integration coverage (December 29, 2026)

- Added a synthetic integration test that builds ZIP archives with the official metadata filenames and directory layout, extracts only the allowlisted CSV/JSON files, and runs the manifest builder for both dev and eval partitions.
- The test verifies sample IDs, train/val/eval split assignment, metadata matching, metadata-only output, and the explicit NOT CLEARED commercial-use status.
- The test uses synthetic records only; it does not download the real FSD50K archives or audio and does not establish dataset clip counts, license eligibility, or model performance.


### Public-launch assessment (December 29, 2026)

- [x] Added `docs/GO_LIVE_READINESS.md` with a go/no-go decision, verified implementation state, and explicit technical, privacy, legal, and model gates.
- [x] Added `marketing/LAUNCH_KIT.md` with truthful concept-validation landing-page copy, social post, reel script, FAQ, and prohibited claims.
- [ ] Public customer launch remains blocked: audio analysis is demo-only; no validated detector or independent performance results exist.
- [ ] Customer data collection remains blocked: feedback storage is unauthenticated and ephemeral; privacy, retention, deletion/export, durable storage, and security controls are incomplete.
- [ ] Commercial AI training remains blocked pending dataset/clip rights review and an appropriately consented, annotated dog-audio corpus.
- [ ] Current safe marketing scope is a waitlist / customer-discovery campaign only, with clear early-prototype disclosure and no audio collection.


### Friend-test safety changes (December 29, 2026)

- [x] Added an in-app acknowledgement before recording/uploading audio to the demo server.
- [x] Clarified in the app that analysis is demo-only and audio is sent to the demo server.
- [x] Changed owner observations to remain in app memory for the current session; they are not uploaded.
- [x] Disabled the unauthenticated backend feedback endpoint and removed ephemeral SQLite feedback storage.
- [ ] Real AI bark detection is still not connected. The current API continues to return a demo response.
- [ ] These changes are not a production privacy/security certification; friend testing must remain limited and supervised.


### Two-way interaction shell (December 30, 2026)

- [x] Added human message entry and a session-only conversation timeline in the Android app.
- [x] Added native speech-to-text integration using `expo-speech-recognition` configured for Expo SDK 54.
- [x] Added spoken playback of familiar, owner-selected dog-training cues using `expo-speech`.
- [x] Added English, Tamil, and Hindi voice locale selection for cue playback.
- [x] Android native build completed successfully after the Expo config correction; latest build: https://expo.dev/accounts/kabadiarun/projects/barkmate-ai/builds/041ea71f-8e0e-409f-9f98-d7dc3a6712a4.
- [ ] The human message is not interpreted by a conversational AI model. Cue playback is a known phrase, not generated dog language.
- [ ] Dog-audio API remains demo-only; no BarkMate-specific model is trained or connected.
- [ ] The conversation timeline is session-only; no cloud history or persistent personal data store is configured.
- [ ] No experiment has yet established that arbitrary generated audio is understood by dogs. Use familiar, positively trained cues and observe responses without coercion.

This is an interaction-shell milestone, not completion of the two-way communication product.


### Human interaction implementation update (December 30, 2026)

- [x] Added native speech-to-text capture for human replies using `expo-speech-recognition` (Expo SDK 54 package line).
- [x] Added spoken cue playback using `expo-speech`.
- [x] Added English, Tamil, and Hindi fixed phrase audio for six familiar cues.
- [x] Added a transparent phrase-matching suggestion for familiar cues, with mandatory owner confirmation before playback.
- [x] Fixed the Expo config plugin list: `expo-speech` is a playback module, not a config plugin; only `expo-audio` and `expo-speech-recognition` are configured as plugins.
- [x] Latest Android CI passed TypeScript validation and all 18 Expo Doctor checks; EAS Android build completed successfully.
- [ ] Smoke-test speech recognition and playback on a physical Android device; speech service availability depends on the device and installed speech provider.
- [ ] Human free-form message intent is not yet interpreted by a generative conversational model. Phrase matching is a small deterministic helper, not natural-language understanding.
- [ ] Dog audio interpretation remains demo-only; no trained BarkMate model is connected.
