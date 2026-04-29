"""Tests for writers.py — pure-function txt/docx serializers."""

from __future__ import annotations

import io

from docx import Document

from writers import build_docx, build_txt


def test_build_txt_returns_utf8_bytes():
    assert build_txt("hello world") == b"hello world"


def test_build_txt_handles_non_ascii():
    assert build_txt("héllo 你好") == "héllo 你好".encode()


def test_build_txt_empty_string():
    assert build_txt("") == b""


def test_build_docx_round_trip():
    text = "Hello world.\n\nSecond paragraph."
    out = build_docx(text)
    assert out[:2] == b"PK"
    doc = Document(io.BytesIO(out))
    paragraphs = [p.text for p in doc.paragraphs]
    assert "Hello world." in paragraphs
    assert "Second paragraph." in paragraphs


def test_build_docx_single_paragraph():
    out = build_docx("just one line")
    doc = Document(io.BytesIO(out))
    assert any("just one line" in p.text for p in doc.paragraphs)


def test_build_docx_preserves_unicode():
    text = "你好 — café"
    out = build_docx(text)
    doc = Document(io.BytesIO(out))
    assert any(text in p.text for p in doc.paragraphs)
