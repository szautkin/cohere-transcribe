# Cohere Transcribe

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![CI](https://github.com/szautkin/cohere-transcribe/actions/workflows/ci.yml/badge.svg)](https://github.com/szautkin/cohere-transcribe/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Node 20+](https://img.shields.io/badge/node-20+-43853d.svg?logo=node.js&logoColor=white)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB.svg?logo=react&logoColor=white)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Code style: Ruff](https://img.shields.io/badge/code_style-ruff-FCC72A.svg)](https://github.com/astral-sh/ruff)
[![Powered by Cohere](https://img.shields.io/badge/powered_by-Cohere-39594D.svg)](https://cohere.com)

> A simple **bring-your-own-key** speech-to-text web app built on
> [Cohere Transcribe](https://huggingface.co/CohereLabs/cohere-transcribe-03-2026).
> Drop in audio, get text, download as `.txt` or `.docx`.

---

## Features

- 🎙️ **14 languages** — English, French, German, Italian, Spanish, Portuguese, Greek, Dutch, Polish, Mandarin, Japanese, Korean, Vietnamese, Arabic
- 🔑 **Bring your own key** — your Cohere API key is forwarded per-request, never persisted server-side. See [SECURITY.md](SECURITY.md).
- 📁 **Common formats** — `.m4a`, `.mp3`, `.wav`, `.flac`, `.ogg`, and friends; auto-decoded to FLAC at 16 kHz mono.
- ✂️ **Long-form** — audio is auto-chunked at 10 minutes to stay under the API's 25 MiB body limit.
- 📄 **Export** — copy to clipboard, download as `.txt` or `.docx`.
- 🌗 **System theme** — automatic light/dark via `prefers-color-scheme`, no JS toggle.
- 🚀 **Modern stack** — FastAPI + React + Vite + TypeScript, no UI framework bloat.

## Quick start

### Prerequisites

- **Python 3.11+** (`brew install python@3.12`)
- **Node 20+** (`brew install node` or use [`nvm`](https://github.com/nvm-sh/nvm))
- **ffmpeg** for `.m4a` decoding (`brew install ffmpeg` / `apt install ffmpeg`)
- A **Cohere API key** — get one at [dashboard.cohere.com/api-keys](https://dashboard.cohere.com/api-keys)

### Install & run

```bash
# Clone
git clone git@github.com:szautkin/cohere-transcribe.git
cd cohere-transcribe

# One-shot install + run (uses Makefile)
make install
make dev
```

Or step-by-step:

```bash
# Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
(cd backend && uvicorn main:app --reload --port 8000) &

# Frontend
(cd frontend && npm install && npm run dev)
```

Open <http://localhost:5173>, paste your Cohere key, drop in an audio file. Done.

## Architecture

```mermaid
flowchart LR
    UI[React UI<br/>Vite + TS] -->|"POST /api/transcribe<br/>Bearer &lt;key&gt;"| API[FastAPI]
    API -->|"librosa decode<br/>→ 10-min FLAC chunks"| FS[(temp files)]
    FS -->|"POST /v2/audio/transcriptions<br/>Bearer &lt;key&gt;"| Cohere[Cohere API<br/>cohere-transcribe-03-2026]
    Cohere -->|"text"| API
    API -->|"JSON {text, duration_s, chunks}"| UI
    UI -->|"POST /api/export/docx"| API
    API -->|"docx bytes"| UI
```

**Why proxy through your own backend?** The browser can't easily decode `.m4a` and write FLAC chunks. The backend uses [librosa](https://librosa.org/) + [soundfile](https://pysoundfile.readthedocs.io/) to do that server-side. The Cohere API key is forwarded but never persisted; see [SECURITY.md](SECURITY.md) for the full threat model.

## API reference

| Endpoint              | Method | Auth     | Description                                                |
| --------------------- | ------ | -------- | ---------------------------------------------------------- |
| `/api/health`         | GET    | —        | Liveness check                                             |
| `/api/languages`      | GET    | —        | Supported language → ISO-639-1 code map                    |
| `/api/transcribe`     | POST   | `Bearer` | Multipart upload (`file`, `language`); returns transcript  |
| `/api/export/txt`     | POST   | —        | `{text, filename}` → `text/plain` download                 |
| `/api/export/docx`    | POST   | —        | `{text, filename}` → `.docx` download                      |

Example:

```bash
curl -X POST http://localhost:8000/api/transcribe \
  -H "Authorization: Bearer $COHERE_API_KEY" \
  -F "file=@meeting.m4a" \
  -F "language=en"
```

## Development

### Project layout

```
backend/
  main.py            # FastAPI routes + auth + export
  transcription.py   # decode → chunk → Cohere → stitch
  writers.py         # build_txt / build_docx → bytes
  pyproject.toml     # ruff, mypy, pytest config
  requirements.txt   # runtime deps
  requirements-dev.txt
  tests/             # pytest suite (no network required)
frontend/
  src/App.tsx        # state, orchestration
  src/api.ts         # typed fetch helpers + safe error parsing
  src/components/    # ApiKeyField · FileDrop · TranscriptPanel
  src/styles.css     # system-theme CSS, no UI lib
  vite.config.ts     # /api proxy → :8000
.github/workflows/   # CI (lint, typecheck, test, build)
```

### Common tasks

```bash
make install     # backend venv + npm install
make dev         # uvicorn + vite, both reloading
make backend     # backend only
make frontend    # frontend only
make lint        # ruff check + eslint
make format      # ruff format + prettier
make typecheck   # mypy + tsc
make test        # pytest
make build       # vite build
make clean       # nuke .venv, node_modules, dist
```

### Code quality

- **Python**: [ruff](https://docs.astral.sh/ruff/) (lint + format), [mypy](https://mypy.readthedocs.io/) (types), [pytest](https://docs.pytest.org/) (tests). Config in [`backend/pyproject.toml`](backend/pyproject.toml).
- **TypeScript**: [ESLint](https://eslint.org/) flat config, [Prettier](https://prettier.io/), `tsc --noEmit` for types.
- **Pre-commit**: `pre-commit install` — runs ruff, prettier, and basic checks on every commit.
- **CI**: GitHub Actions runs the full lint + typecheck + test + build matrix on every PR.

### Tests

```bash
cd backend && pytest
```

The test suite is self-contained — no Cohere API key or network access required. It exercises the auth/parsing logic, file writers, and FastAPI routes via `TestClient`.

## Roadmap

- [ ] Stream chunk-by-chunk transcript over Server-Sent Events
- [ ] Single-source language list (frontend fetches `/api/languages` on load)
- [ ] Speaker diarization (when Cohere supports it)
- [ ] Timestamp output (when Cohere supports it)
- [ ] Browser-side audio decoding (drop server-side ffmpeg dependency)
- [ ] Docker / Compose for one-command deploy

## Contributing

PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). For security issues, see [SECURITY.md](SECURITY.md). All contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Acknowledgments

This app is a thin shell around the work of the [**Cohere**](https://cohere.com) and **Cohere Labs** teams, who released [`cohere-transcribe-03-2026`](https://huggingface.co/CohereLabs/cohere-transcribe-03-2026) under Apache 2.0 along with hosted API access. Read more in their [docs](https://docs.cohere.com/reference/create-audio-transcription).

## License

[Apache License 2.0](LICENSE) — same as the upstream Cohere Transcribe model.
