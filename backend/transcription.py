"""Cohere Transcribe service: decode audio, chunk if needed, call API, return text.

Stateless: every call takes its own API key. Nothing is cached between requests.
"""
from __future__ import annotations

import logging
import math
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import cohere
import librosa
import numpy as np
import soundfile as sf

logger = logging.getLogger(__name__)

MODEL_ID = "cohere-transcribe-03-2026"
TARGET_SR = 16_000
# 10-minute chunks ≈ 12 MB FLAC at 16 kHz mono — under Cohere's 25 MiB body limit.
CHUNK_SECONDS = 600

LANGUAGES: dict[str, str] = {
    "English": "en",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Spanish": "es",
    "Portuguese": "pt",
    "Greek": "el",
    "Dutch": "nl",
    "Polish": "pl",
    "Chinese (Mandarin)": "zh",
    "Japanese": "ja",
    "Korean": "ko",
    "Vietnamese": "vi",
    "Arabic": "ar",
}


class TranscriptionError(Exception):
    """Raised when transcription fails. status maps to HTTP status."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class TranscriptionResult:
    text: str
    duration_s: float
    chunks: int
    language: str


ProgressCb = Callable[[int, int], None]


def _load_audio(path: Path) -> np.ndarray:
    try:
        audio, _ = librosa.load(str(path), sr=TARGET_SR, mono=True)
    except Exception as e:  # noqa: BLE001
        raise TranscriptionError(400, f"Could not decode audio: {e}") from e
    if len(audio) == 0:
        raise TranscriptionError(400, "Audio file is empty.")
    return audio


def _write_flac(audio: np.ndarray, path: Path) -> Path:
    sf.write(str(path), audio, TARGET_SR, format="FLAC")
    return path


def _call_api(client: cohere.ClientV2, file_path: Path, language: str) -> str:
    try:
        with open(file_path, "rb") as fh:
            resp = client.audio.transcriptions.create(
                model=MODEL_ID,
                language=language,
                file=fh,
            )
    except cohere.core.api_error.ApiError as e:
        status = getattr(e, "status_code", 502) or 502
        message = _safe_message(e)
        raise TranscriptionError(status, f"Cohere API error: {message}") from e
    except Exception as e:  # noqa: BLE001
        raise TranscriptionError(502, f"Network/SDK error calling Cohere: {e}") from e

    text = getattr(resp, "text", None)
    if text is None and isinstance(resp, dict):
        text = resp.get("text")
    if not text:
        raise TranscriptionError(502, "Empty response from Cohere transcription API.")
    return text.strip()


def _safe_message(err: Exception) -> str:
    body = getattr(err, "body", None)
    if isinstance(body, dict) and body.get("message"):
        return str(body["message"])
    return str(err)


def transcribe(
    audio_path: Path,
    api_key: str,
    language: str = "en",
    progress_cb: ProgressCb | None = None,
) -> TranscriptionResult:
    if not api_key:
        raise TranscriptionError(401, "Cohere API key is required.")
    if language not in LANGUAGES.values():
        raise TranscriptionError(400, f"Unsupported language: {language}")

    client = cohere.ClientV2(api_key=api_key)
    audio = _load_audio(audio_path)

    duration_s = len(audio) / TARGET_SR
    chunk_samples = CHUNK_SECONDS * TARGET_SR
    n_chunks = max(1, math.ceil(len(audio) / chunk_samples))
    logger.info("audio loaded: %.1fs -> %d chunk(s)", duration_s, n_chunks)

    work_dir = Path(tempfile.mkdtemp(prefix="cohere_transcribe_"))
    try:
        parts: list[str] = []
        for i in range(n_chunks):
            if progress_cb:
                progress_cb(i, n_chunks)
            start = i * chunk_samples
            end = min(start + chunk_samples, len(audio))
            chunk_path = _write_flac(audio[start:end], work_dir / f"chunk_{i:03d}.flac")
            parts.append(_call_api(client, chunk_path, language))
        if progress_cb:
            progress_cb(n_chunks, n_chunks)
    finally:
        for f in work_dir.glob("*"):
            f.unlink(missing_ok=True)
        work_dir.rmdir()

    return TranscriptionResult(
        text=" ".join(p for p in parts if p),
        duration_s=duration_s,
        chunks=n_chunks,
        language=language,
    )
