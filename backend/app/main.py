from fastapi import FastAPI, UploadFile, File, Form, HTTPException

app = FastAPI(title="BarkMate AI API", version="0.3.2")
MAX_BYTES = 20 * 1024 * 1024
# Allow multipart boundaries and small form fields in addition to the audio payload.
MAX_REQUEST_BYTES = MAX_BYTES + 1024 * 1024
READ_CHUNK_BYTES = 1024 * 1024

class RequestBodyTooLarge(Exception):
    pass


class AudioRequestSizeLimitMiddleware:
    """Reject oversized audio requests while ASGI receives the body.

    UploadFile parsing happens before the endpoint runs, so endpoint-only checks
    are too late to protect multipart parsing from oversized request bodies.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("path") != "/api/audio/analyze":
            await self.app(scope, receive, send)
            return

        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        raw_length = headers.get(b"content-length")
        if raw_length:
            try:
                if int(raw_length) > MAX_REQUEST_BYTES:
                    await self._reject(send)
                    return
            except ValueError:
                await self._reject(send)
                return

        total = 0

        async def limited_receive():
            nonlocal total
            message = await receive()
            if message["type"] == "http.request":
                total += len(message.get("body", b""))
                if total > MAX_REQUEST_BYTES:
                    raise RequestBodyTooLarge()
            return message

        try:
            await self.app(scope, limited_receive, send)
        except RequestBodyTooLarge:
            await self._reject(send)

    @staticmethod
    async def _reject(send):
        body = b"Audio request exceeds the 21 MB request limit"
        await send({"type": "http.response.start", "status": 413,
                    "headers": [(b"content-type", b"text/plain; charset=utf-8"),
                                (b"content-length", str(len(body)).encode("ascii"))]})
        await send({"type": "http.response.body", "body": body})


app.add_middleware(AudioRequestSizeLimitMiddleware)
ALLOWED = {"audio/mp4", "audio/m4a", "audio/mpeg", "audio/wav", "audio/x-wav", "application/octet-stream"}


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "BarkMate AI", "analysis_mode": "demo",
            "feedback_collection": "disabled", "feedback_storage": "none"}


@app.post("/api/audio/analyze")
async def analyze_audio(file: UploadFile = File(...), dog_name: str = Form("My dog", max_length=80),
                       breed: str = Form("", max_length=80)):
    if file.content_type not in ALLOWED:
        raise HTTPException(status_code=415, detail="Unsupported audio type")

    # Read incrementally and stop as soon as the configured limit is exceeded.
    # This avoids buffering an arbitrarily large upload into application memory.
    chunks = []
    total_bytes = 0
    while True:
        chunk = await file.read(READ_CHUNK_BYTES)
        if not chunk:
            break
        total_bytes += len(chunk)
        if total_bytes > MAX_BYTES:
            raise HTTPException(status_code=413, detail="Audio exceeds 20 MB limit")
        chunks.append(chunk)
    if total_bytes == 0:
        raise HTTPException(status_code=400, detail="Empty audio file")

    return {
        "dog_name": dog_name, "breed": breed or None,
        "classification": "unknown — demo mode", "possible_emotion": None,
        "confidence": None,
        "explanation": "Audio received. A validated bark-classification model is not connected yet.",
        "recommendation": "Record naturally occurring behaviour and note the situation.",
        "model_version": "demo-0.3.1", "is_demo": True
    }

