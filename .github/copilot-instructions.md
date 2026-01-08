# Copilot/AI Agent Instructions — MusikVcg

Short, actionable notes to help an AI coding agent be productive in this repo.

## Big picture (what runs and why)
- This is a Pyrogram-based Telegram music bot. The entrypoint is `python -m MusikVcg` (see `MusikVcg/__main__.py`).
- Plugins live in `MusikVcg.modules` (Pyrogram plugin root). Each module handles commands/callbacks and calls into services/helpers.
- Key services:
  - `MusikVcg.services.downloaders` (e.g., `youtube.py`) — fetch media (uses `yt_dlp`).
  - `MusikVcg.services.converter` — converts media to raw audio for streaming using `ffmpeg`.
  - `MusikVcg.services.callsmusic` — manages pytgcalls GroupCalls and per-chat playback instances.
  - `MusikVcg.services.queues` — in-memory per-chat queue abstraction.
- Typical flow: user command -> module (e.g., `modules/play.py`) -> downloader -> converter -> enqueue -> `callsmusic` streams.

## How to run locally / debug
- Install Python deps: `pip install -r requirements.txt` and make sure system `ffmpeg` is installed (Dockerfile installs it). The code expects `ffmpeg` binary available in PATH.
- Create `local.env` (copy `MusikVcgV2/example.env` if needed) or set env vars directly.
- Start: `python3 -m MusikVcg` (Docker: `docker build -t musikvcg .` then run. Heroku support via `heroku.yml`/`app.json`).
- Logs and errors print to stdout; run locally and observe console for stack traces.
- Note: on startup `__main__.py` downloads `BG_IMAGE` into `./etc/foreground.png` (network call) — tests or offline runs may want to stub this.

## Critical environment variables (must set)
(defined in `MusikVcg/config.py`)
- `API_ID`, `API_HASH` (pyrogram/Telegram API)
- `BOT_TOKEN` (bot account token)
- `SUDO_USERS` **(space-separated ints)** — required; code does `getenv("SUDO_USERS").split()` and maps to int
- `SESSION_NAME`, `BOT_NAME`, `ASSISTANT_NAME`, `DURATION_LIMIT` (minutes), `ARQ_API_KEY` (optional, used by ARQ-related features)
- `COMMAND_PREFIXES` controls command prefixes (default `/ !`), used by `MusikVcg.helpers.filters.command`

If startup fails, check these env vars first (missing/invalid `SUDO_USERS` or API credentials cause immediate failure).

## Code patterns & conventions to follow
- Commands are implemented with Pyrogram decorators: use `@Client.on_message(filters.command(...))` or the wrapper `helpers.filters.command(...)` to respect `COMMAND_PREFIXES`.
- Use `helpers.decorators.authorized_users_only` and `function.admins` for permission checks (see `modules/*` and `function/admins.py`).
- Use `services.downloaders` for fetching media (don’t reimplement download logic). `services.convert` returns raw file path for `callsmusic`.
- Use `services.queues.put/get/is_empty` to interact with the per-chat queue.
- `callsmusic` exports high-level controls: `start(chat_id)`, `stop`, `set_stream(chat_id, file)`, `pause`, `resume`, `mute`, `unmute`.
- When adding UI buttons, callback_data strings are simple tokens (e.g., `play`, `pause`, `skip`); callback handlers expect these values (see `modules/play.py`).
- Artifacts and working folders: `downloads/` (yt_dlp output), `raw_files/` (converted .raw), and temp images (`background.png`, `final.png`). Keep cleanup in mind.

## Integrations & external behavior to be aware of
- Third-party libraries: `pytgcalls`, `yt_dlp`, `ffmpeg` (system), `python-arq` (ARQ API calls), `youtube-search`/`youtube-search-python`.
- External network calls: BG_IMAGE fetch on startup; YouTube downloads; ARQ API calls. When testing, consider mocking/stubbing these.
- Duration limit enforcement: `services/downloaders/youtube.py` enforces `DURATION_LIMIT` (minutes) and raises `DurationLimitError`.

## Tests, CI, and missing automation
- There are currently no unit tests or CI configs in the repo. Be conservative when changing core services (download/conversion/calls) — these are integration-heavy and depend on external services and ffmpeg.

## Quick editing-guide (where to add things)
- Add new commands in `MusikVcg/modules/` (one file per feature is common). Follow the decorator-based style and reuse helpers/services.
- If you need shared helpers, add them under `MusikVcg/helpers/` or `MusikVcg/function/` depending on intent (helper vs runtime function).

## Safety / license
- Project licensed under GNU AGPL v3 (see README and LICENSE). Keep derived changes compatible with AGPL.

---
If anything here is unclear or you want more detail about any file (entrypoints, `callsmusic` lifecycle, or example command implementations), tell me which area to expand and I’ll iterate. ✅
