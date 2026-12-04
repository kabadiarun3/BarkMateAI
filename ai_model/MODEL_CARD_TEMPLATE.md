# BarkMate bark-event model card — template

> Status: NOT A RELEASED MODEL. Complete every section with measured evidence before any app-facing model claim.

## 1. Model identity
- Model name:
- Version / immutable artifact hash:
- Owner:
- Date:
- Framework / runtime:
- Input sample rate, channels, duration and encoding:
- Output labels and decision threshold:

## 2. Intended use
- Intended task: detect a bark-like acoustic event in a short recording.
- Intended users:
- Supported recording devices and environments:
- Explicitly out of scope: translating dog language, identifying exact intent/emotion, diagnosis, and veterinary advice.

## 3. Data provenance and rights
For every source, record:
- Dataset / collection name and version:
- Source URL / record ID:
- Individual recording IDs:
- Dog/source pseudonymous IDs:
- License / consent evidence and attribution:
- Commercial-use review outcome:
- Collection date and jurisdiction:
- Retention / deletion conditions:

No dataset is approved merely because a public download is available. Do not train until intended use is cleared by the rights holder and reviewed for the product's commercial context.

## 4. Annotation protocol
- Bark-event definition:
- Positive/negative and ambiguous label definitions:
- Annotator qualifications:
- Number of independent annotators:
- Disagreement resolution:
- Inter-annotator agreement:
- Context metadata captured separately from acoustic labels:
- Quality-control sample and adjudication notes:

Owner-provided context must not be treated as objective ground truth for emotion or intent.

## 5. Data split and leakage controls
- Train dog IDs:
- Validation dog IDs:
- Locked test dog IDs:
- Source/uploader/household/device overlap checks:
- Duplicate and near-duplicate detection:
- Confirmation that no dog or recording source crosses splits:

A random clip-level split is insufficient when clips from the same dog or source can occur in multiple partitions.

## 6. Evaluation
Report the locked test set and confidence intervals where feasible:
- Number of dogs, sessions, clips and positive events:
- Precision:
- Recall:
- F1:
- False-positive rate:
- False negatives / missed events:
- Confusion matrix:
- Performance by device, environment, dog cohort and relevant acoustic conditions:
- Calibration method and calibration results, if probabilities are shown:
- Threshold selection procedure:
- Baseline comparison:
- Independent replication:

Do not report an accuracy figure without the test-set definition, class balance, dog-level independence, and evaluation procedure.

## 7. Robustness and safety
- Performance on speech, music, TV, knocks, coughs, other animals and outdoor noise:
- Quiet / reverberant / noisy environments:
- Multiple dogs and overlapping sounds:
- Failure modes:
- User-facing uncertainty and abstention behavior:
- Welfare review:
- Misuse and over-reliance risks:
- Human escalation guidance:

## 8. Privacy and security
- Whether raw audio is retained:
- Explicit consent flow:
- Encryption in transit and at rest:
- Access controls:
- Retention schedule:
- User deletion process:
- Incident response owner:
- Third-party processors:

## 9. Deployment and monitoring
- Model artifact registry:
- API model version:
- Rollback procedure:
- Drift monitoring:
- Error / complaint monitoring:
- Revalidation schedule:
- Kill switch:
- Supported app versions:

## 10. Release decision
- Data-rights approval:
- Scientific review:
- Privacy/security review:
- Welfare review:
- Product approval:
- Release scope:
- Known limitations displayed to users:
- Sign-off names and dates:

Until every required gate is complete, the product must remain in explicit demo mode and must not display a model confidence or behavioral interpretation.
