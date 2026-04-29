"""FastAPI app: BYOK transcription via Cohere + simple export endpoints."""
from __future__ import annotations

import logging
import os
import re
import tempfile
from pathlib import Path

from fastapi import FastAPI, Form, Header, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from transcription import LANGUAGES, TranscriptionError, transcribe
from writers import build_docx, build_txt

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("cohere_transcribe")

MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "200"))
ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

app = FastAPI(title="Cohere Transcribe", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in ALLOWED_ORIGINS if o.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def extract_bearer(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(401, "Missing Cohere API key. Provide it in the API key field.")
    m = re.match(r"^\s*Bearer\s+(.+)\s*$", authorization, re.IGNORECASE)
    if not m:
        raise HTTPException(401, "Authorization header must be 'Bearer <key>'.")
    key = m.group(1).strip()
    if not key:
        raise HTTPException(401, "API key is empty.")
    return key


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "model": "cohere-transcribe-03-2026"}


@app.get("/api/languages")
def languages() -> dict:
    return {"languages": LANGUAGES}


@app.post("/api/transcribe")
async def transcribe_endpoint(
    file: UploadFile,
    language: str = Form("en"),
    authorization: str | None = Header(default=None),
) -> dict:
    api_key = extract_bearer(authorization)

    if not file.filename:
        raise HTTPException(400, "No file uploaded.")

    suffix = Path(file.filename).suffix or ".audio"
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024

    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    tmp_path = Path(tmp.name)
    try:
        size = 0
        while chunk := await file.read(1 << 20):
            size += len(chunk)
            if size > max_bytes:
                raise HTTPException(413, f"File exceeds upload limit of {MAX_UPLOAD_MB} MB.")
            tmp.write(chunk)
        tmp.close()

        try:
            result = transcribe(tmp_path, api_key=api_key, language=language)
        except TranscriptionError as e:
            raise HTTPException(e.status, e.message) from e

        return {
            "text": result.text,
            "duration_s": result.duration_s,
            "chunks": result.chunks,
            "language": result.language,
        }
    finally:
        try:
            tmp.close()
        except Exception:
            pass
        tmp_path.unlink(missing_ok=True)


class ExportPayload(BaseModel):
    text: str = Field(min_length=1)
    filename: str = Field(default="transcript", min_length=1, max_length=120)


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._") or "transcript"
    return cleaned[:120]


@app.post("/api/export/txt")
def export_txt(payload: ExportPayload) -> Response:
    name = _safe_filename(payload.filename)
    return Response(
        content=build_txt(payload.text),
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{name}.txt"'},
    )


@app.post("/api/export/docx")
def export_docx(payload: ExportPayload) -> Response:
    name = _safe_filename(payload.filename)
    return Response(
        content=build_docx(payload.text),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{name}.docx"'},
    )
