# Security notes: localhost services and browser origins

QuillKey runs two local services:

| Service | Address | Who should reach it |
| --- | --- | --- |
| QuillKey backend (FastAPI) | `127.0.0.1:8765` | the QuillKey desktop app and the QuillKey Chrome extension |
| LanguageTool (Docker) | `127.0.0.1:8010` | the QuillKey backend |

## Threat: web pages talking to localhost

Binding to `127.0.0.1` keeps other machines out, but it does **not** keep out web pages open in your own browser. Any site can `fetch("http://127.0.0.1:8765/history")` or open `ws://127.0.0.1:8765/ws`. With a permissive CORS policy (`allow_origins=["*"]`) such a page could read the text snippets stored in `/history` and use the local LLM.

## Mitigations

- **Origin allowlist.** Every HTTP request and WebSocket handshake is checked before it reaches a handler. Requests with no `Origin` header (the desktop app, which uses `httpx`) and requests from `chrome-extension://` origins are allowed. Every other origin gets `403`, and a disallowed WebSocket is closed with code `1008` (policy violation) before it is accepted.
- **CORS** only answers preflights from `chrome-extension://<id>` origins, only for `GET`/`POST` and `Content-Type`.
- **WebSockets** are checked by hand, because browsers do not apply CORS to them.
- **LanguageTool** is published on `127.0.0.1` only, not on every interface, so other devices on the network can't use it.
- **Tests** in `tests/test_origin_guard.py` cover each of these and run in CI on every push.

## Known limits

- Any installed Chrome extension can present a `chrome-extension://` origin. Pinning the QuillKey extension's ID, or a per-install shared token, would close that gap.
- Local processes running as the same user are trusted, as with any localhost tool.

## Reporting

Please open a GitHub issue or contact the author on [LinkedIn](https://www.linkedin.com/in/yoshwan-pathipati).
