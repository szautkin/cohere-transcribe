"""Route-level tests via FastAPI TestClient (no Cohere network calls)."""

from __future__ import annotations

import io

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["model"] == "cohere-transcribe-03-2026"


def test_languages_endpoint():
    res = client.get("/api/languages")
    assert res.status_code == 200
    body = res.json()
    assert "languages" in body
    langs = body["languages"]
    assert langs["English"] == "en"
    assert langs["Arabic"] == "ar"
    assert len(langs) == 14


def test_transcribe_without_auth_returns_401():
    res = client.post(
        "/api/transcribe",
        files={"file": ("test.wav", b"fake", "audio/wav")},
        data={"language": "en"},
    )
    assert res.status_code == 401


def test_transcribe_with_invalid_auth_format_returns_401():
    res = client.post(
        "/api/transcribe",
        files={"file": ("test.wav", b"fake", "audio/wav")},
        data={"language": "en"},
        headers={"Authorization": "Token foo"},
    )
    assert res.status_code == 401


def test_export_txt_returns_text_with_attachment_header():
    res = client.post("/api/export/txt", json={"text": "hello world", "filename": "demo"})
    assert res.status_code == 200
    assert res.content == b"hello world"
    assert res.headers["content-type"].startswith("text/plain")
    assert "demo.txt" in res.headers["content-disposition"]


def test_export_docx_returns_zip_signature():
    res = client.post("/api/export/docx", json={"text": "hello", "filename": "demo"})
    assert res.status_code == 200
    assert res.content[:2] == b"PK"
    assert "demo.docx" in res.headers["content-disposition"]


def test_export_filename_sanitized_against_path_traversal():
    res = client.post("/api/export/txt", json={"text": "x", "filename": "../bad/name"})
    assert res.status_code == 200
    cd = res.headers["content-disposition"]
    assert "/" not in cd.split("filename=")[1]
    assert ".." not in cd.split("filename=")[1]


def test_export_rejects_empty_text():
    res = client.post("/api/export/txt", json={"text": "", "filename": "demo"})
    assert res.status_code == 422


def test_export_rejects_overlong_filename():
    res = client.post("/api/export/txt", json={"text": "x", "filename": "a" * 200})
    assert res.status_code == 422


def test_export_handles_large_text():
    big = "word " * 10_000
    res = client.post("/api/export/docx", json={"text": big, "filename": "big"})
    assert res.status_code == 200
    assert len(res.content) > 0
    # basic sanity: docx is a zip
    assert res.content[:2] == b"PK"
    # also exercise reading it back
    from docx import Document

    doc = Document(io.BytesIO(res.content))
    full = " ".join(p.text for p in doc.paragraphs)
    assert "word" in full
