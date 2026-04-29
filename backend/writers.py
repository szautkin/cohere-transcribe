"""Pure functions that turn transcript text into downloadable file bytes."""

from __future__ import annotations

import io

from docx import Document


def build_txt(text: str) -> bytes:
    return text.encode("utf-8")


def build_docx(text: str) -> bytes:
    doc = Document()
    paragraphs = text.split("\n\n") if "\n\n" in text else [text]
    for para in paragraphs:
        doc.add_paragraph(para)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
