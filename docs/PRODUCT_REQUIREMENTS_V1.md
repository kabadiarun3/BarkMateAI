# BarkMate AI — Product Requirements and Release Plan (v1)

## Product definition

BarkMate AI's long-term product objective is **two-way dog-human communication**. A dog vocalizes; BarkMate analyzes the vocalization and context and communicates a cautious interpretation in the human's language. The human replies naturally; BarkMate recognizes the human's intent and selects or generates an appropriate dog-directed cue or response. The app maintains context across turns and learns individual dog-specific patterns and trained cue associations.

Bark detection is an enabling capability, not the product definition. The system must distinguish measured signals, owner observations, model hypotheses, learned cues, and observed dog responses. It must not present an unverified hypothesis as a literal translation or claim that a dog understands an arbitrary generated sound.

### Product promise
"Bring dogs and humans closer through two-way, context-aware communication."

### Product principles
1. Evidence before interpretation: distinguish measured audio events, owner observations, model inferences, and advice.
2. Uncertainty is a feature: show "not sure" rather than inventing a confident answer.
3. Individual baselines: compare a dog with its own history before comparing across dogs.
4. Welfare first: never recommend provoking, frightening, punishing, or stressing a dog to collect data.
5. Privacy by design: recording is explicit, minimal, private by default, and deletable.
6. Human expertise: urgent health concerns and persistent distress route to a veterinarian or qualified behavior professional.

## Target users

- Primary: dog owners who want to understand recurring barking and behavior patterns.
- Secondary: trainers and qualified behavior professionals who want owner-authorized observation summaries.
- Later: veterinary practices, shelters, and pet-care providers, subject to separate consent and workflow validation.

## MVP scope (Android-first)

### A. Dog profile
- Dog name (optional), age, breed/mix (optional), size (optional), and household context.
- Profile fields must be optional unless required for a specific feature.
- No inference of breed, health, or temperament from an uploaded image in the MVP.

### B. Capture
- User-initiated audio recording with clear microphone permission.
- Visible recording state, duration, cancel, and retry.
- Explain that the app records the surrounding environment, which may capture people.
- Never record continuously in the background in the MVP.
- Do not retain raw audio by default after processing; if retention is introduced for an opt-in research program, use separate consent and retention controls.

### C. Signal detection
Initial target: dog-bark event vs non-bark / uncertain.
- Output event timestamps and an event-level score only after validation.
- Distinguish dog bark from human speech, TV, music, other animals, knocks, alarms, and environmental noise.
- Do not infer emotion, intent, aggression, illness, or a cause from audio alone.
- A YAMNet AudioSet Bark score is a baseline feature, not a validated dog-specific detector.

### D. Context capture
Owner can optionally tag context after the event:
- visitor/doorbell
- play/excitement context
- left alone
- outside sound
- attention-seeking (owner's observation, not model truth)
- other / unsure
- free-text note

Store context as owner-reported observation with source and timestamp. Do not convert it into a verified behavioral label.

### E. Timeline
- Event date/time, detected signal (once validated), optional owner context, and note.
- Filter by date and context.
- Allow owner edit and delete.
- Do not display fabricated summaries or inferred emotional states.

### F. Guidance
- Initially static, reviewed educational guidance, not personalized medical advice.
- Give low-risk, welfare-positive suggestions.
- Escalate persistent distress, sudden behavior change, breathing difficulty, suspected pain, or injury to a veterinarian.
- Avoid diagnosis, treatment, and medication recommendations.

## Two-way communication capabilities and staged delivery

1. Dog-to-human: detect and classify vocalizations, combine them with context, and communicate evidence-backed hypotheses in the owner's language.
2. Human-to-dog: recognize human speech and intent, then select a familiar cue or welfare-reviewed response that the individual dog has learned.
3. Conversation manager: maintain context across dog vocalizations, human replies, emitted cues, and observed responses.
4. Personalization: learn each dog's sound patterns and cue-response associations without assuming every dog communicates identically.
5. Multimodal context: optional body-language/video analysis only with explicit consent and a validated evaluation plan.
6. Professional share: owner-controlled export of a timeline for a trainer or veterinarian.
7. Wearable integration: only after the mobile communication product demonstrates retention and value.

The full two-way communication experience is the product objective. Each capability must be released only when its own evidence and welfare gates are met.

## Non-goals and prohibited claims

- "Translate dog language" or "know exactly what your dog says."
- Claims that a bark means a specific emotion or intention without validated evidence.
- Aggression, disease, pain, or separation-anxiety diagnosis from a sound clip.
- A numerical confidence percentage unless calibrated and independently evaluated.
- Background microphone surveillance in the MVP.
- Training on customer audio without explicit, separate, revocable consent.
- Sharing recordings or observations with third parties by default.

## Data and model requirements

### Dataset provenance
Every training/evaluation sample must record:
- stable sample ID and source ID
- source and acquisition date
- license/permission and attribution text
- consent scope, if privately collected
- dog ID (pseudonymous), where known
- recording environment/device, if known
- annotation status and annotator/reviewer
- split assignment and any transformations

FSD50K is a general sound-event dataset, not a dog-specific corpus. It includes 51,197 clips and 200 classes; its Bark category has 536 examples in the explorer. Labels can be incomplete in the development set, and each clip has its own license. The dataset as a collection also has separate terms. Do not assume the presence of an individual CC0/CC-BY clip clears all commercial use. Seek rights-holder and legal review before any commercial training/deployment use.

### Annotation protocol
- Label audible dog bark, non-bark, uncertain, and overlapping/mixed audio.
- Where feasible, record event start/end times and source type.
- Use at least two independent annotators for a subset and adjudicate disagreements.
- Expert review is required before assigning behavioral interpretations.
- Owner context is auxiliary metadata, not ground truth for acoustic labels.

### Evaluation protocol
- Split by dog and recording source, not random clips alone.
- Lock an independent test set before threshold tuning.
- Report precision, recall, F1, false-positive rate, and confusion matrix.
- Report subgroup performance by device, environment, distance, breed/size only where sample sizes support it.
- Inspect calibration before displaying probabilities.
- Document sample count, class balance, exclusions, and confidence intervals.
- Release gate: no user-facing detection claim until a pre-registered acceptance threshold is met on a representative independent test set and reviewed.

## Privacy, security, and reliability gates

Before public customer launch:
- authenticated accounts and secure session handling
- private durable database with access controls and backups
- encryption in transit and at rest
- no public object URLs for recordings
- documented purpose, consent, retention, deletion, and export
- separate opt-in for research/data contribution
- deletion propagation across primary storage, backups according to policy, and derived datasets where feasible
- rate limits, upload size/type/duration limits, malware/content validation
- abuse monitoring and incident response
- privacy notice and terms reviewed for target markets
- clear handling of bystander audio and local legal obligations
- observability without logging raw audio or unnecessary personal data
- disaster recovery and service health monitoring

The current Render Free demo with ephemeral storage is not a production data platform. Do not collect customer audio or sensitive account data on it.

## Release stages

### Stage 0 — Existing technical demo
Android recording flow, demo API, owner-observed context feedback, experimental YAMNet score inspector, evaluation utility, and CI checks. This stage is not a validated AI product.

### Stage 1 — Research prototype
Verify dataset formats and rights; assemble a small permitted research set; run reproducible baseline inference; manually review predictions; measure performance; publish an internal experiment report.

### Stage 2 — Private alpha
Only after a validated detector and secure storage exist. Invite a small group with explicit consent; measure false positives, failure modes, and usefulness.

### Stage 3 — Public MVP
Ship only validated capabilities, privacy controls, deletion/export, support processes, and stable infrastructure.

### Stage 4 — Differentiation
Personalized baselines, professional sharing, multimodal context, and carefully evaluated interactive audio research.

## Product metrics

- Capture completion and failure rate
- Percentage of recordings with usable audio
- Detection precision/recall and false-positive rate on independent test data
- Owner correction rate and "not sure" rate
- Weekly active dog profiles and 4-week retention
- Helpful/not-helpful feedback on guidance
- Deletion request completion time
- Privacy/security incidents (target: zero)
- Professional referral / share usage

Do not optimize engagement at the expense of dog welfare or false certainty.

## Immediate engineering priorities

1. Validate FSD50K metadata schema and license filtering against official files.
2. Add reproducible dataset-manifest tests and provenance reporting.
3. Create a curated, consented dog-specific pilot dataset with human review.
4. Execute YAMNet on real files only after permissions and sample provenance are recorded.
5. Add a prediction adapter behind a feature flag; keep demo response clearly labelled until validated.
6. Replace ephemeral demo feedback storage before collecting real user data.
7. Add account, deletion, privacy, and security controls before public alpha.
