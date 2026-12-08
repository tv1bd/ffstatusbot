import asyncio
import os
from pathlib import Path

import status_api

_BASE_DIR = Path(__file__).resolve().parent

# On hosting platforms (Render etc.) accounts.json is supplied through the
# ACCOUNTS_JSON environment variable so the credentials never get committed
# to the repository. Write it out before the bot code starts.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

_acc_path = _BASE_DIR / "accounts.json"

# Simple env vars: BOT_UID + BOT_PASSWORD + BOT_REGION
_bot_uid = os.getenv("BOT_UID", "").strip()
_bot_pass = os.getenv("BOT_PASSWORD", "").strip()
_bot_region = os.getenv("BOT_REGION", "BD").strip()

if _bot_uid and _bot_pass:
    import json as _json
    _cfg = {
        "default_region": _bot_region,
        "rotate_hours": {"IND": 1.5, "default": 1.5},
        "accounts": [{"region": _bot_region, "uid": _bot_uid, "password": _bot_pass, "enabled": True}]
    }
    _acc_path.write_text(_json.dumps(_cfg, ensure_ascii=False), encoding="utf-8")
    print(f"[BOOT] accounts.json written from BOT_UID/BOT_PASSWORD env vars.")

elif os.getenv("ACCOUNTS_JSON", "").strip():
    import json as _json
    try:
        _parsed = _json.loads(os.getenv("ACCOUNTS_JSON").lstrip("\ufeff").strip())
        _acc_path.write_text(_json.dumps(_parsed, ensure_ascii=False), encoding="utf-8")
        print("[BOOT] accounts.json written from ACCOUNTS_JSON env var.")
    except Exception as _exc:
        print(f"[BOOT] ACCOUNTS_JSON invalid: {_exc!r}")

elif _acc_path.exists():
    import json as _json
    _raw = _acc_path.read_text(encoding="utf-8-sig")
    _acc_path.write_text(_raw.lstrip("\ufeff"), encoding="utf-8")

else:
    print("[BOOT] No account env vars set and no accounts.json found.")

_MAIN_NAMESPACE = {
    "__name__": "main_original",
    "__file__": str(Path(__file__).with_name("main_original.py").resolve()),
}

with open(_MAIN_NAMESPACE["__file__"], "r", encoding="utf-8") as _source:
    exec(compile(_source.read(), _MAIN_NAMESPACE["__file__"], "exec"), _MAIN_NAMESPACE)


async def main():
    runner = await status_api.start_server()
    try:
        await _MAIN_NAMESPACE["run_all"]()
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
