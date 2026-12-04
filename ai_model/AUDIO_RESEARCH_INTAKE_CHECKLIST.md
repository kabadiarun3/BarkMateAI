# Audio research intake checklist

Use this checklist before any recording is admitted to a BarkMate research dataset.

## A. Permission and purpose
- [ ] Collection purpose and planned use are written down.
- [ ] The owner has given informed, recorded consent.
- [ ] The recording rights and intended commercial/research use are clear.
- [ ] Third-party voices or bystanders are excluded or separately consented.
- [ ] No recording was obtained by frightening, provoking, restraining, or distressing a dog.
- [ ] The owner can request withdrawal and deletion using a documented process.

## B. Privacy and storage
- [ ] A pseudonymous dog ID is assigned; do not put owner names in filenames.
- [ ] Audio is transferred over HTTPS.
- [ ] Storage is private and access-controlled.
- [ ] Encryption at rest and backup policy are documented.
- [ ] Retention period and deletion owner are recorded.
- [ ] No public bucket, public repository, or chat upload is used as the dataset store.

## C. Recording metadata
- [ ] Sample ID and dog ID are unique.
- [ ] Date/time is recorded only to the precision needed.
- [ ] Device, microphone, sample rate and channel count are recorded.
- [ ] Environment and distance are described where known.
- [ ] Context is recorded as owner-observed metadata, not a verified emotion label.
- [ ] Audio integrity and duration are checked.
- [ ] Duplicate / near-duplicate check is completed.

## D. Annotation
- [ ] Bark event / no-bark / ambiguous definitions are applied consistently.
- [ ] Annotator and annotation version are recorded.
- [ ] Independent second review is completed for the required sample.
- [ ] Disagreements are adjudicated and documented.
- [ ] Ambiguous clips remain ambiguous rather than being forced into a class.

## E. Split and evaluation integrity
- [ ] Dog ID is assigned to exactly one of train, validation or locked test.
- [ ] Household/source overlap is checked.
- [ ] Device/environment coverage is reviewed.
- [ ] Hard negatives are included.
- [ ] Test labels are locked before model tuning.
- [ ] Dataset manifest and license/consent evidence are versioned.

## Admission rule
If rights, consent, privacy, dog-level split integrity, or annotation provenance is missing, exclude the recording from training and evaluation until corrected. Never use a Render Free ephemeral filesystem as the research dataset store.
