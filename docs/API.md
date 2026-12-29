# API

## GET /api/health
Returns API status and makes clear that audio analysis is demo-only and feedback collection is disabled.

## POST /api/audio/analyze
Multipart: `file`, optional `dog_name` (maximum 80 characters), optional `breed` (maximum 80 characters).
Checks MIME type, empty file, and a 20 MB maximum. The server reads the upload incrementally in bounded chunks and stops once the limit is exceeded. Returns an explicit demo response; no trained classifier is connected. Audio is processed transiently by the endpoint and is not written to application storage. This is not a complete privacy guarantee for hosting/provider infrastructure.

## POST /api/feedback
Disabled. The endpoint was removed because the previous implementation accepted unauthenticated owner notes and stored them in ephemeral SQLite. The friend-test app keeps observations on the device session only and does not upload them.

## Friend-test limitations
This is not a production API. It has no account authentication, owner-level authorization, production monitoring, durable storage, deletion/export workflow, or validated bark detector. Do not use it for sensitive audio, private conversations, children, or veterinary decisions.
