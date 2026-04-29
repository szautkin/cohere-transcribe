# Contributing

Thanks for taking the time to contribute! This project aims to stay **simple, DRY, SOLID, and robust** — please keep that in mind when proposing changes.

## Quick start

```bash
git clone git@github.com:szautkin/cohere-transcribe.git
cd cohere-transcribe
make install        # backend venv + frontend npm install
make dev            # both servers, hot-reload
```

## Workflow

1. **Fork** the repository and create a topic branch:
   ```bash
   git checkout -b feat/something-useful
   ```
2. **Make your change.** Keep PRs focused — one logical change per PR.
3. **Run the local checks** before pushing:
   ```bash
   make lint
   make typecheck
   make test
   ```
4. **Open a PR** against `main`. Reference any related issue. Fill out the PR template.
5. **CI must pass** — lint, typecheck, test, and frontend build all run on every PR.

## Code quality

| Layer    | Tools                                 | Config                       |
| -------- | ------------------------------------- | ---------------------------- |
| Backend  | ruff (lint+format), mypy, pytest      | `backend/pyproject.toml`     |
| Frontend | ESLint, Prettier, `tsc --noEmit`      | `frontend/eslint.config.js`  |
| Repo     | EditorConfig, pre-commit hooks        | `.editorconfig`, `.pre-commit-config.yaml` |

To enable pre-commit hooks locally:

```bash
pip install pre-commit
pre-commit install
```

## Style guide

- **Python**: ruff handles formatting and most lints. Prefer explicit types on public functions. Avoid clever code.
- **TypeScript**: keep components small and prop-typed. Avoid global state; lift state in `App.tsx`.
- **Errors**: at the API boundary, raise `TranscriptionError(status, message)`. Don't leak the API key in error messages.
- **Tests**: every backend feature should have at least one pytest test that runs without network access. Use FastAPI's `TestClient` for route-level tests.
- **Comments**: only when the *why* is non-obvious. Don't restate the code.

## Adding a new export format

1. Add a `build_<format>(text: str) -> bytes` function to `backend/writers.py`.
2. Add a corresponding `/api/export/<format>` route in `backend/main.py`.
3. Wire a button into `frontend/src/components/TranscriptPanel.tsx`.
4. Add a test in `backend/tests/test_writers.py` and one for the route.

## Reporting bugs / requesting features

Use the issue templates. Include:

- What you expected
- What happened (with logs/screenshots if relevant)
- Versions: Python, Node, browser, OS
- A minimal repro if possible

## Code of conduct

By participating, you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).
