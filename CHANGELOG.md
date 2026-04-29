# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-04-29

### Added

- Initial release.
- FastAPI backend (`backend/`) with `/api/health`, `/api/languages`, `/api/transcribe`, `/api/export/{txt,docx}`.
- Bring-your-own-key auth via `Authorization: Bearer <key>` header — never persisted server-side.
- Long-form audio support: server-side decoding to 16 kHz mono FLAC and chunking at 10 minutes to stay under Cohere's 25 MiB body limit.
- React + Vite + TypeScript frontend (`frontend/`) with file drop zone, language picker, transcript view, copy button, and `.txt` / `.docx` download.
- System theme via `prefers-color-scheme` — no JS toggle.
- 14 supported languages (English, French, German, Italian, Spanish, Portuguese, Greek, Dutch, Polish, Mandarin, Japanese, Korean, Vietnamese, Arabic).
- Code quality: ruff, mypy, pytest for Python; ESLint, Prettier, tsc for TypeScript.
- CI on GitHub Actions: lint + typecheck + test for both stacks.
- Apache 2.0 license, matching the upstream Cohere Transcribe model.

[Unreleased]: https://github.com/szautkin/cohere-transcribe/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/szautkin/cohere-transcribe/releases/tag/v0.1.0
