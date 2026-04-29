# Security Policy

## Threat model — bring-your-own-key

This app is intentionally **stateless with respect to credentials**. The only sensitive value it handles is the user's Cohere API key, which travels through three places:

1. **Browser memory / `localStorage`.** The key is held in React state. If the user opts in to "Remember in this browser", it is also written to `localStorage` for that origin. The user can clear it any time by unchecking the box.
2. **Authorization header** on each request to this app's backend (`Authorization: Bearer <key>`).
3. **Cohere SDK** invocation, which forwards the key to `api.cohere.com` over TLS.

The backend **does not log, persist, or cache** the key. A fresh `cohere.ClientV2` is constructed per request and discarded.

### What this implies

- ✅ A single user running this on `localhost` has a threat surface roughly equivalent to using `curl` with the key.
- ✅ Keys never appear in server logs (no logging of headers; uvicorn defaults are used).
- ⚠️ If you **deploy this multi-tenant on a shared server**, anyone who controls the server (or compromises it) can intercept keys in flight. Treat this app as user-installed software, not as a credential vault.
- ⚠️ `localStorage` is readable by any script on the same origin. If you embed third-party scripts, they can exfiltrate the key. Don't.
- ⚠️ Audio uploads are buffered to a temp file on disk (cleaned up `try/finally`). If the OS doesn't clear `/tmp` aggressively, fragments may persist.

### TLS

Always run behind HTTPS in production. The provided dev setup is HTTP-only on `localhost`, which is fine locally but unsafe on a public network.

### Upload size limit

The backend caps uploads at `MAX_UPLOAD_MB` (default 200 MB). Override via env var.

### CORS

By default the backend allows `http://localhost:5173` and `http://127.0.0.1:5173`. Tighten this with `ALLOWED_ORIGINS=https://your-domain.example` in production.

## Reporting a vulnerability

If you find a security issue, **please do not open a public GitHub issue.** Email the maintainer (see commit history for contact) with:

- A clear description of the issue
- Steps to reproduce
- Affected versions / commit SHA
- Suggested fix, if any

Expect a response within 7 days. Once the issue is resolved, we will credit you in the changelog unless you prefer to remain anonymous.

## Supported versions

Only the `main` branch is supported. This project uses calendar-style releases; security fixes are applied to the latest release only.
