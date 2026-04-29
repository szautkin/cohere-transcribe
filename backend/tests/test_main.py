"""Unit tests for main.py helpers (no network, no I/O)."""

from __future__ import annotations

import pytest
from fastapi import HTTPException

from main import _safe_filename, extract_bearer


class TestExtractBearer:
    def test_strips_prefix(self):
        assert extract_bearer("Bearer abc123") == "abc123"

    def test_case_insensitive_scheme(self):
        assert extract_bearer("bearer xyz") == "xyz"
        assert extract_bearer("BEARER xyz") == "xyz"

    def test_strips_surrounding_whitespace(self):
        assert extract_bearer("Bearer  spaces  ") == "spaces"

    def test_missing_header_raises_401(self):
        with pytest.raises(HTTPException) as exc:
            extract_bearer(None)
        assert exc.value.status_code == 401

    def test_empty_header_raises_401(self):
        with pytest.raises(HTTPException) as exc:
            extract_bearer("")
        assert exc.value.status_code == 401

    def test_no_bearer_prefix_raises_401(self):
        with pytest.raises(HTTPException) as exc:
            extract_bearer("just-a-key")
        assert exc.value.status_code == 401

    def test_bearer_with_no_key_raises_401(self):
        with pytest.raises(HTTPException) as exc:
            extract_bearer("Bearer ")
        assert exc.value.status_code == 401


class TestSafeFilename:
    def test_path_traversal_neutralized(self):
        result = _safe_filename("../etc/passwd")
        assert ".." not in result
        assert "/" not in result

    def test_replaces_invalid_chars_with_underscore(self):
        assert _safe_filename("file with spaces") == "file_with_spaces"

    def test_keeps_valid_chars(self):
        assert _safe_filename("normal-file.name_v1") == "normal-file.name_v1"

    def test_empty_falls_back_to_default(self):
        assert _safe_filename("") == "transcript"

    def test_only_invalid_chars_falls_back_to_default(self):
        assert _safe_filename("///") == "transcript"
        assert _safe_filename("...") == "transcript"

    def test_truncates_to_120_chars(self):
        very_long = "a" * 500
        assert len(_safe_filename(very_long)) == 120
