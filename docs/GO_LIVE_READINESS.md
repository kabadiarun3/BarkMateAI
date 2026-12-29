# BarkMate AI — Go-live readiness assessment

**Assessment date:** 29 December 2026  
**Decision:** NOT READY for public customer use or paid AI marketing.  
**Permitted next step:** non-collecting concept validation / waitlist marketing, clearly labelled as an early prototype.

## Verified product state

- Android Expo application has a dog profile, microphone recording flow, API upload, and owner-observed context form.
- The API currently returns `unknown — demo mode`; it does not run a bark detector.
- The API does not retain uploaded audio in its endpoint, but the app sends the recording to the hosted API.
- The unauthenticated feedback endpoint has been disabled. The friend-test app keeps the latest observation in app memory only; it is not uploaded and may be lost when the app closes.
- There is no account system, owner-level access control, durable production database, documented retention schedule, or production incident process.
- YAMNet is an experimental score-inspection utility. No real BarkMate model has been trained or validated, and no accuracy results are available.
- The FSD50K manifest tooling is metadata-only. Real official metadata has not yet been processed in the project environment, and clip-level licenses plus dataset-level terms require review.
- Android APK build and prior physical-device smoke test were completed; that is not equivalent to a production security, privacy, compatibility, or load test.

## Launch gate

| Area | Current state | Gate |
|---|---|---|
| Audio intelligence | Demo response only; no detector | Block public AI claims |
| Model evaluation | No real independent test results | Block detection claims |
| Data rights | No approved training corpus | Block commercial model training |
| Privacy notice / consent | Not complete for public collection | Block customer data collection |
| Authentication / authorization | Not implemented | Block accounts and private data |
| Feedback storage | API collection disabled; app note is session-only | No customer data collection |
| Deletion / export | Not implemented | Block public data collection |
| Security / abuse controls | Partial upload limits only | Block production API |
| Monitoring / backup / recovery | Not production-verified | Block production SLA |
| Android app | Preview flow tested | Suitable only for supervised internal testing |
| Marketing | Claims can be prepared | Waitlist / concept validation only |

## What can safely happen now

1. Publish a concept page and collect interest through a third-party waitlist provider only after its own privacy notice and data handling are reviewed.
2. Interview dog owners and trainers without asking them to upload audio or sensitive pet/owner data.
3. Run supervised usability sessions with test devices and synthetic/non-sensitive examples.
4. Use the app internally as a demo and state plainly that analysis is not live AI.
5. Keep public copy focused on observing barking patterns and the problem being explored—not translation, emotion detection, diagnosis, or proven AI accuracy.

## Required before a private customer alpha

- Implement a complete privacy notice and explicit consent before any audio is transmitted; the current app has a basic recording acknowledgement, not a reviewed legal notice.
- Decide whether audio is ever retained. Default should be no retention.
- Add authentication, authorization, secure durable storage, deletion/export, retention limits, and auditable access controls before storing customer notes.
- Replace Render Free ephemeral storage; configure encrypted managed database, backups, restoration tests, rate limits, monitoring, and incident response.
- Have privacy terms and legal obligations reviewed for India and any other target market, including bystander audio.
- Complete Android permission, interruption, poor-network, retry, device compatibility, and security testing.
- Recruit a small, consented, diverse dog-audio pilot; document provenance and expert-reviewed labels.
- Evaluate on a locked dog/source-independent test set and publish measured precision, recall, F1, false-positive rate, and limitations before showing any detection result.
- Have a qualified veterinary behavior professional review all guidance and escalation wording.

## Required before public AI launch

All private-alpha gates plus:
- A validated detector with documented acceptance criteria and representative field performance.
- Calibrated scores if probabilities are shown; otherwise do not show confidence percentages.
- Production support, incident handling, service monitoring, backup/restore, and release rollback.
- Final privacy policy, terms, support contact, store listing disclosures, and legal review.
- A clear capability matrix separating measured events, owner observations, model inference, and educational guidance.

## Explicit non-claims

Do not claim that BarkMate translates dog language, knows what a dog is saying, identifies emotions or intent, detects aggression/illness, or provides veterinary advice. Do not publish model accuracy, confidence, or dataset volume claims without independently verifiable evidence.

## Owner decisions / external dependencies

These cannot be completed by repository changes alone:
- Production hosting and database account/billing ownership.
- Legal/privacy review and final business entity/contact details.
- Rights-holder permissions for any dataset use not clearly authorized.
- Real dog recordings collected with consent and expert annotation.
- Physical-device testing across representative Android devices.
- Support ownership and response commitments.
