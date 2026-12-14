# 🪶 QuillKey

<p>
  <a href="https://github.com/YoshwanPathipati/quillkey/actions/workflows/ci.yml"><img src="https://github.com/YoshwanPathipati/quillkey/actions/workflows/ci.yml/badge.svg" alt="CI"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT License"/></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Windows"/>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+"/>
  <img src="https://img.shields.io/badge/backend-FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/grammar-LanguageTool-1E3A8A" alt="LanguageTool"/>
  <img src="https://img.shields.io/badge/LLM-Ollama%20(local)-000000?logo=ollama&logoColor=white" alt="Ollama"/>
  <img src="https://img.shields.io/badge/data-never%20leaves%20localhost-16A34A" alt="Local only"/>
</p>

A private, system-wide writing assistant for Windows — the Grammarly experience, running **100% on your machine**. Grammar and spelling from a local LanguageTool server, style coaching and AI rewrites from a local LLM via Ollama. No subscription, no API keys, no data ever leaving localhost.

Like Grammarly Desktop, QuillKey uses **Windows UI Automation**: it reads the text field you're working in (in any app — Word, Notepad, browsers, Discord, Slack), so it sees your whole text including what was there before you started typing.

## What it does

| | |
|---|---|
| 🔴 **Underlines in any app** | Errors are underlined right over the host application, color-coded: red grammar · yellow spelling · blue style · green clarity |
| 🟢 **Floating dot** | A Grammarly-style dot sits in the corner of the field you're writing in: red with the issue count, green ✓ when clean. Click it to open the suggestion card |
| 🪶 **Suggestion card** | Modern dark card with each fix, its explanation, one-click **Fix** (applied surgically anywhere in the text — your cursor never moves), **Fix all**, and **Copy corrected** |
| ⚡ **Autocorrect while typing** | `teh` + space → `the`, instantly, like a phone keyboard. Capitalized words (names) are never touched |
| ✂️ **`Ctrl+Alt+G`** | Fix all grammar/spelling in the selected text, in place, in any app |
| ✨ **`Ctrl+Alt+R`** | Rewrite the selected text with the local LLM — polish a LinkedIn post or email in one keystroke, tuned to your writing mode |
| 🎛️ **Writing modes** | Professional · Academic · Creative · Social — set in the tray menu, changes what the AI optimizes for |
| 📊 **Progress tracking** | Every accepted fix is logged to SQLite: acceptance rate, writing streak, top recurring mistakes |

The tray menu also shows your running fix count and streak, and has a "Pause for 30 minutes" for screen-sharing or gaming.

## Architecture

```mermaid
flowchart TD
    A["Any app: Word, Slack, browsers, Discord"] -->|"UI Automation reads the focused field"| T["QuillKey tray app"]
    T -->|"underline overlay + floating dot"| A
    T -->|"surgical fixes: UIA range select + replace"| A
    K["Global typing monitor"] -->|"instant autocorrect on word completion"| T
    T -->|"HTTP, no Origin header"| B
    X["Chrome extension (optional)"] -->|"chrome-extension:// origin"| B
    W["Any other web page"] -.->|"403 / WebSocket closed 1008"| B
    B["FastAPI backend, 127.0.0.1:8765<br/>origin guard"] --> L["LanguageTool in Docker, 127.0.0.1:8010<br/>grammar + spelling"]
    B --> O["Ollama, local LLM<br/>clarity, tone, rewrites"]
    L --> M["Merged suggestions"]
    O --> M
    M --> D[("SQLite: sessions, accepted fixes, stats")]
```

## Prerequisites

- **Docker Desktop** (for LanguageTool)
- **Python 3.11+**
- **Ollama** with a model — `llama3.1:8b` recommended (`ollama pull llama3.1:8b`). Auto-detects what's installed: `llama3.1:8b → mistral → llama3 → qwen2.5 → first available`.

## Setup (one time)

```
pip install -r backend/requirements.txt
pip install -r desktop/requirements.txt
```

## Run

Double-click **`start.bat`** — starts LanguageTool, the backend, and puts QuillKey in your tray. Then click into any text field and write.

## Optional: Chrome extension

An in-browser variant with a full sidebar (live writing metrics, coach tab with tips and weekly stats): `chrome://extensions` → Developer mode → Load unpacked → `extension/`. Toggle with **Alt+G**. The desktop app already covers browsers, so this is for people who want the metrics dashboard.

## Privacy

- Everything runs on localhost, with no network calls at runtime.
- The backend only accepts requests from the QuillKey desktop app and extension; other websites in your browser cannot query it (see [SECURITY.md](SECURITY.md)). LanguageTool is bound to `127.0.0.1`, not your LAN.
- The typing monitor skips windows whose title mentions "password".
- Terminals and code editors (Windows Terminal, VS Code, JetBrains, …) are excluded — QuillKey won't touch your code.
- Text buffers live in RAM only; SQLite stores just error/fix pairs for the Coach stats.

## Known limitations

- Underlines and the dot need the app to expose UI Automation text (almost everything modern does: Office, browsers, Notepad, Discord, Slack). For apps that don't, autocorrect and both hotkeys still work everywhere.
- The AI style coach (tray toggle, off by default) adds clarity/tone/rewrite to the card but takes 5–15 s per paragraph on an RTX 4050 with an 8B model.
- Google Docs works via the desktop app (it watches the field, not the page DOM) — but Docs' canvas renderer exposes limited UIA text, so underline positions there can be approximate; the card and hotkeys are reliable.

## File structure

```
quillkey/
├── backend/
│   ├── main.py              # FastAPI: /check /rewrite /explain /stats … + WebSocket
│   ├── languagetool.py      # LanguageTool client
│   ├── ollama_client.py     # Ollama client + prompt templates
│   ├── vocabulary.py        # weak-word upgrader
│   ├── database.py          # SQLite
│   └── tips.py              # 50 writing tips
├── desktop/                 # the QuillKey app
│   ├── app.py               # entry point: tray, orchestration, hotkeys
│   ├── uia.py               # UI Automation: read fields, locate spans, select
│   ├── monitor.py           # global typing monitor (autocorrect trigger)
│   ├── corrector.py         # backend client + key/clipboard injection
│   ├── overlay.py           # click-through underline overlay
│   ├── indicator.py         # floating status dot
│   └── popup.py             # suggestion card + toasts
├── extension/               # optional Chrome extension
├── docker-compose.yml       # LanguageTool (port 8010)
├── start.bat                # one-click launcher
├── tests/                   # pytest: origin guard for the localhost API
├── SECURITY.md              # threat model: localhost services vs browser origins
└── README.md
```

## Author

Built by **Yoshwan Pathipati**, software engineer focused on cloud security and AI.
[LinkedIn](https://www.linkedin.com/in/yoshwan-pathipati) · [GitHub](https://github.com/YoshwanPathipati) · [Portfolio](https://yoshwanpathipati.com)
