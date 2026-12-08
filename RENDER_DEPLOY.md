# Render Deployment Guide

## What gets deployed
The bot (multi-account login + in-game /status command) plus the HTTP JSON API.

## Steps

1. Push the project to a **private** GitHub repo. `.gitignore` already excludes
   `.env`, `accounts.json`, `.venv314/`, `__pycache__/` and `decoded/`.

2. On Render: **New -> Blueprint**, point it at the repo. It reads `render.yaml`.

3. Set the required environment variables (Render asks for them, they are
   marked `sync: false` in the blueprint):
   - `ADMIN_GAME_UID` — your Free Fire UID
   - `STATUS_API_KEY` — the API key (any long random string; generate with
     `python -c "import secrets; print(secrets.token_hex(32))"`)
   - `ACCOUNTS_JSON` — the **full contents** of accounts.json, as one line
     of JSON. At boot, main.py validates it and writes it to accounts.json,
     so the credentials stay out of git.

4. Deploy. Build: `pip install -r requirements.txt`. Start: `python main.py`.

5. The API binds to `0.0.0.0:$PORT` automatically (Render sets `PORT`).
   Health check: `https://<your-app>.onrender.com/health`
   Status: `https://<your-app>.onrender.com/api/status/<uid>` with header
   `X-API-Key: <key>`.

## Notes
- Use at least the Starter plan. The free plan sleeps the instance after
  15 minutes without HTTP traffic, which kills the bot's TCP connections.
  If you must stay free, ping `/health` from an uptime monitor every few
  minutes, but that is against the spirit of the free tier.
- Local `.env` file: `STATUS_API_HOST`/`STATUS_API_PORT` are removed there
  on purpose; on Render the platform `PORT` always wins.
