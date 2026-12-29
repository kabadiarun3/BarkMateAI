# BarkMate AI — Two-way communication architecture

## Product objective

BarkMate is intended to support an ongoing, two-way interaction between a dog and a human:

1. Dog vocalizes; BarkMate analyzes the audio and available context, then communicates a cautious, understandable interpretation to the human.
2. Human responds naturally by voice; BarkMate recognizes the human's words and intent, then selects or generates a dog-directed cue or response.
3. BarkMate maintains conversation context and learns dog-specific associations from consented, observed interactions.

This is the product target. Bark detection is an enabling capability, not the product definition.

## Scientific operating model

Dogs learn associations between acoustic cues, tone, gestures, context, and outcomes. BarkMate should model those observable associations. A dog responding to a trained word demonstrates learned cue recognition; it does not prove that all dogs share a universal spoken vocabulary or that an individual bark has one fixed translation.

Therefore, user-facing outputs must distinguish:
- measured acoustic event (e.g. bark-like vocalization detected)
- context supplied by the owner
- model inference (a ranked, uncertainty-aware hypothesis)
- learned cue understood by this individual dog
- observed dog response after a cue

Do not present hypotheses as literal translations or assert that generated audio is understood by a dog until a controlled evaluation supports that claim.

## System architecture

### A. Dog-to-human audio intelligence
- Capture short, user-initiated audio; never continuous background recording by default.
- Validate audio quality and detect overlapping speech/noise.
- Acoustic front end: dog vocalization / non-vocalization / uncertain, event boundaries, and relevant acoustic embeddings.
- Dog-specific classifier: bark, whine, growl, howl, yelp, pant/other vocalization where supported by labelled data.
- Context model: combine vocal pattern, time, environment, owner-selected context, and optional body-language observations.
- Interpretation layer: return a small set of cautious hypotheses with evidence and uncertainty; abstain when evidence is weak.
- Human-language layer: explain the interpretation in the owner's selected language, without claiming exact translation.

### B. Human-to-dog interaction
- Capture human speech only after an explicit user action and permission.
- Speech recognition converts the owner's words into text.
- Intent layer identifies the requested interaction (reassure, recall, pause, play, reward, trained cue, etc.).
- Dog-specific cue profile stores cues the owner has deliberately trained with the dog, including phrase, language, tone, and observed response.
- Response planner selects a familiar cue or a welfare-reviewed sound/voice response. It must not invent arbitrary bark sounds or imply a dog understands an untrained phrase.
- Audio renderer speaks the cue using a familiar, consistent voice/tone. Owner-recorded voice may be considered only with explicit consent and device-side controls.
- Observe the dog's response and let the owner record whether the dog responded. This is an observation, not automatic proof of understanding.

### C. Conversation manager
- Maintain a session timeline of dog events, owner replies, BarkMate interpretations, emitted cues, and observed responses.
- Track per-dog learned cue associations and context; keep model inference separate from owner-reported labels.
- Support correction, undo, and "not sure".
- Personalization must be dog-specific; do not assume a cue learned by one dog transfers to another.

### D. Learning and model training
- Build separate tasks rather than one opaque "dog translator":
  1. vocalization detection and event segmentation
  2. vocalization type classification
  3. context-conditioned behavioral hypothesis ranking
  4. individual dog cue-response learning
  5. human speech intent recognition
  6. dog-directed cue selection and response evaluation
- Training records need provenance, consent scope, dog pseudonymous ID, device/environment, timestamps, annotator identity/qualification, label confidence, and split assignment.
- Use multiple annotators and qualified canine behavior review for behavioral labels. Owner context is auxiliary evidence, not acoustic ground truth.
- Split evaluation by dog and recording source; lock an independent test set. Report precision, recall, F1, false-positive rate, calibration, subgroup performance, and abstention rate.
- Evaluate dog response to emitted cues with pre-defined, welfare-reviewed outcomes. Do not provoke dogs or withhold care/rewards to create data.
- Dataset licensing and commercial rights must be reviewed before training or product use.

## Data strategy

Public sound-event datasets such as FSD50K and AudioSet can support general audio-event baselines. They are not a sufficient dog communication corpus and do not provide the context, individual dog identity, cue learning history, and observed response labels required for the full product.

The core differentiating dataset must be collected through an opt-in research program with dog owners and qualified annotators. No customer recording may enter training by default. Consent for service processing and consent for model training must be separate, explicit, and revocable.

## Implementation stages and gates

### Stage 0 — Existing prototype (current)
- Android dog profile, audio recording/upload, demo API.
- Research scripts for YAMNet score inspection, metadata filtering, evaluation, and preprocessing tests.
- No BarkMate-specific trained model; API response is demo-only.

### Stage 1 — Functional interaction shell
- Add human speech capture/transcription and spoken response playback.
- Add dog-specific trained-cue profile and conversation event schema.
- Add a transparent interaction timeline.
- Keep dog-audio interpretation labelled as unavailable until an actual model is connected.
- Do not describe cue playback as dog-language translation.

### Stage 2 — Audio intelligence research prototype
- Verify permitted dataset metadata and rights.
- Run a reproducible general audio baseline on permitted audio.
- Assemble a dog-specific, consented and expert-reviewed pilot corpus.
- Train and compare dog vocalization models; evaluate on dog/source-independent test data.
- Connect the model behind a feature flag only after the acceptance criteria are met.

### Stage 3 — Context-aware dog-to-human hypotheses
- Train and evaluate context-conditioned hypotheses on an appropriately annotated corpus.
- Validate against independent expert review and owner usefulness.
- Display uncertainty and abstain when unsupported.

### Stage 4 — Personalized human-to-dog interaction
- Support individual dog cue learning and response tracking.
- Test whether cues are recognized and useful for each dog.
- Expand to generated or adapted audio only after welfare-reviewed controlled testing.

### Stage 5 — Private alpha and production
- Authentication, authorization, encrypted storage, deletion/export, retention, audit controls, monitoring, backups, incident response, legal/privacy review, and operational support.
- Only validated capabilities are marketed as functional.

## Current blockers

The blockers are concrete engineering and evidence requirements, not a change in product ambition:
- No approved dog-specific labelled dataset is present in the repository.
- No BarkMate model has been trained.
- YAMNet is a general sound-event baseline and has not been run/evaluated on a permitted BarkMate corpus.
- The API still returns a demo response.
- Human speech recognition, response planning, dog-specific cue learning, and conversation management are not yet implemented.
- There are no independent dog-response experiments proving that BarkMate-generated cues are understood.
- Production data protection and hosting are incomplete.

## Non-negotiable product integrity

The long-term ambition is two-way dog-human communication. The product must not claim universal dog-language translation, exact emotional interpretation, or dog comprehension of generated sounds without evidence. A credible system that learns each dog's patterns and familiar cues is preferable to a confident but fabricated translator.
