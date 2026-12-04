# API

## GET /api/health
Returns API status and makes clear that audio analysis is demo-only.

## POST /api/audio/analyze
Multipart: `file`, optional `dog_name` (maximum 80 characters), optional `breed` (maximum 80 characters).
Checks MIME type, empty file, and a 20 MB maximum. The server reads the upload incrementally in bounded chunks and stops once the limit is exceeded. Returns an explicit demo response; no trained classifier is connected.

## POST /api/feedback
JSON: `dog_name`, `observed_context`, optional `owner_note`.
Allowed contexts: `doorbell_or_visitor`, `play`, `left_alone`, `outside_sound`, `attention`, `unknown`.
Stores owner-observed context in SQLite. This is contextual feedback, not verified emotion ground truth.

## Privacy note
This starter does not persist uploaded audio. Feedback storage is local SQLite in the backend container. Production needs authentication, retention/deletion controls, encryption, consent and access controls, durable storage, and edge-level request-size/rate limits.
