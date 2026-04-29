"""Tests for transcription module constants and error class."""

from __future__ import annotations

import pytest

from transcription import (
    CHUNK_SECONDS,
    LANGUAGES,
    MODEL_ID,
    TARGET_SR,
    TranscriptionError,
    transcribe,
)


def test_languages_count_matches_model_card():
    assert len(LANGUAGES) == 14


def test_languages_use_iso_639_1_codes():
    for label, code in LANGUAGES.items():
        assert isinstance(label, str) and label
        assert len(code) == 2
        assert code.islower()


def test_required_languages_present():
    for code in ("en", "fr", "de", "es", "ja", "zh", "ar"):
        assert code in LANGUAGES.values()


def test_chunk_seconds_under_25_mib_when_encoded_as_flac():
    # 16 kHz mono FLAC averages ~16-22 KB/s.
    # 600s * 22 KB/s ~= 13 MB, comfortably under the 25 MiB API body limit.
    estimated_max_bytes = CHUNK_SECONDS * 22_000
    assert estimated_max_bytes < 25 * 1024 * 1024


def test_target_sample_rate_is_16khz():
    assert TARGET_SR == 16_000


def test_model_id_pinned():
    assert MODEL_ID == "cohere-transcribe-03-2026"


def test_transcription_error_carries_status_and_message():
    err = TranscriptionError(429, "rate limited")
    assert err.status == 429
    assert err.message == "rate limited"
    assert "rate limited" in str(err)


def test_transcribe_rejects_empty_api_key(tmp_path):
    f = tmp_path / "fake.wav"
    f.write_bytes(b"x")
    with pytest.raises(TranscriptionError) as exc:
        transcribe(f, api_key="", language="en")
    assert exc.value.status == 401


def test_transcribe_rejects_unsupported_language(tmp_path):
    f = tmp_path / "fake.wav"
    f.write_bytes(b"x")
    with pytest.raises(TranscriptionError) as exc:
        transcribe(f, api_key="dummy", language="xx")
    assert exc.value.status == 400
