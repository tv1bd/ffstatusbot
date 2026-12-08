"""
Standalone Free Fire player status checker.

Flask application with packet helpers and minimal protobuf decoding.
HTML template is in templates/index.html.

Project by: Delta Bhai YT
Developed & Maintained by: RedZed (PARAHEX Team)
"""

from __future__ import annotations

import json
import os
import socket
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from functools import wraps
from typing import Any

import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from flask import Flask, jsonify, render_template, request, session, redirect, url_for

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

APP_TITLE = "PARAHEX Status Console"
DEFAULT_GAME_VERSION = "1.123.1"
DEFAULT_RELEASE_VERSION = "OB53"
DEFAULT_LOGIN_URL = "https://loginbp.ggpolarbear.com/"
GARENA_TOKEN_URL = "https://100067.connect.garena.com/oauth/guest/token/grant"
STATIC_AES_KEY = b"Yg&tc%DEuh6%Zc^8"
STATIC_AES_IV = b"6oyZDr22E3ychjM%"

app = Flask(__name__)
app.secret_key = "PARAHEX_ADMIN_SECRET_2026_JIHAD"


# ── Authentication decorator ──────────────────────────────────────────────────

def login_required(f):
    """Decorator to protect routes that require admin login."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_authenticated"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


# ── Bot state ────────────────────────────────────────────────────────────────
# All access to _bot must go through _bot_lock.
_bot_lock = threading.Lock()
_bot: dict[str, Any] = {
    "sock": None,
    "key": None,
    "iv": None,
    "connected": False,
    "account_uid": None,
    "account_name": None,
    "region": None,
    "endpoint": None,
    "connected_at": None,
    "last_error": None,
}

# Prevents two threads from trying to (re)connect at the same time.
_connect_lock = threading.Lock()
# Serializes socket send/recv so concurrent watchlist checks don't interleave packets.
_socket_io_lock = threading.Lock()


# ── Config ───────────────────────────────────────────────────────────────────

def load_all_accounts() -> list[dict[str, str]]:
    """Load all bot accounts from config."""
    config_json_str = os.environ.get("CONFIG_JSON")
    
    if config_json_str:
        try:
            cfg = json.loads(config_json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid CONFIG_JSON environment variable: {e}")
    else:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
    
    # Support both old single-account and new multi-account format
    if "accounts" in cfg:
        accounts = cfg.get("accounts", [])
    else:
        # Migrate old format to new
        accounts = [{
            "id": "default",
            "name": "Default Account",
            "bot_uid": cfg.get("bot_uid", ""),
            "bot_password": cfg.get("bot_password", "")
        }]
    
    if not accounts:
        raise ValueError("No bot accounts configured")
    
    return accounts


def get_active_account() -> dict[str, str]:
    """Get the currently active account."""
    config_json_str = os.environ.get("CONFIG_JSON")
    
    if config_json_str:
        try:
            cfg = json.loads(config_json_str)
        except json.JSONDecodeError:
            cfg = {}
    else:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        try:
            with open(config_path, "r") as f:
                cfg = json.load(f)
        except Exception:
            cfg = {}
    
    active_id = cfg.get("active_account", "bot1")
    accounts = load_all_accounts()
    
    for acc in accounts:
        if acc.get("id") == active_id:
            return acc
    
    # Fallback to first account
    return accounts[0] if accounts else {}


def load_config() -> tuple[str, str]:
    """Load active account credentials."""
    account = get_active_account()
    uid = str(account.get("bot_uid", "")).strip()
    pwd = str(account.get("bot_password", "")).strip()
    if not uid or not pwd:
        raise ValueError("bot_uid or bot_password missing in config")
    return uid, pwd


# ── Watchlist persistence and realtime status cache ───────────────────────────
WATCHLIST_PATH = os.path.join(os.path.dirname(__file__), "watchlist.json")
_watchlist_lock = threading.Lock()
_watchlist: list[dict[str, Any]] = []
_watchlist_status: dict[str, Any] = {}


def ensure_watchlist_file() -> None:
    if not os.path.exists(WATCHLIST_PATH):
        with open(WATCHLIST_PATH, "w", encoding="utf-8") as f:
            json.dump([], f)


def load_watchlist() -> list[dict[str, Any]]:
    ensure_watchlist_file()
    with open(WATCHLIST_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        return []
    return data


def save_watchlist(data: list[dict[str, Any]]) -> None:
    with open(WATCHLIST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def normalize_uid(uid: str) -> str:
    return str(uid).strip()


def add_watchlist_uid(uid: str, alias: str = "", tags: str = "") -> None:
    uid = normalize_uid(uid)
    if not uid.isdigit():
        raise ValueError("UID must be numeric.")

    with _watchlist_lock:
        if any(item.get("uid") == uid for item in _watchlist):
            raise ValueError("UID already exists in watchlist.")

        item = {
            "uid": uid,
            "alias": alias,
            "tags": tags,
            "added_at": int(time.time()),
            "order": len(_watchlist),  # Add order field
        }
        _watchlist.append(item)
        save_watchlist(_watchlist)


def remove_watchlist_uid(uid: str) -> None:
    uid = normalize_uid(uid)
    with _watchlist_lock:
        before = len(_watchlist)
        _watchlist[:] = [item for item in _watchlist if item.get("uid") != uid]
        if len(_watchlist) == before:
            raise ValueError("UID not found in watchlist.")
        save_watchlist(_watchlist)


def get_watchlist() -> list[dict[str, Any]]:
    with _watchlist_lock:
        # Sort by order field (newest first if order not set)
        sorted_list = sorted(_watchlist, key=lambda item: item.get("order", len(_watchlist)))
        return [dict(item) for item in sorted_list]


def get_watchlist_status(uid: str) -> dict[str, Any]:
    status = _watchlist_status.get(uid)
    if status is None:
        return {"status": "unknown", "error": "No status cached yet.", "updated_at": None}
    return status


def refresh_watchlist_status() -> None:
    watchlist = get_watchlist()
    if not watchlist:
        return

    ok, msg = ensure_connected()
    if not ok:
        for item in watchlist:
            _watchlist_status[item["uid"]] = {
                "status": "offline",
                "error": f"Bot offline: {msg}",
                "updated_at": int(time.time()),
            }
        return

    def _check_one(item: dict) -> tuple[str, dict]:
        uid = item["uid"]
        result, error = do_status_check(uid)
        return uid, {
            "status": result.get("status") if result else "offline",
            "mode": result.get("mode") if result else "Unknown",
            "squad_count": result.get("squad_count") if result else 0,
            "squad_max": result.get("squad_max") if result else 0,
            "playing_time": result.get("playing_time") if result else {"minutes": 0, "seconds": 0},
            "device_type": result.get("device_type") if result else None,
            "error": error,
            "updated_at": int(time.time()),
        }

    # Use a thread pool — socket I/O is serialized by _socket_io_lock inside
    # do_status_check, so this is safe even with a single shared socket.
    max_workers = min(len(watchlist), 8)
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_check_one, item): item for item in watchlist}
        for future in as_completed(futures):
            try:
                uid, status = future.result()
                _watchlist_status[uid] = status
            except Exception as exc:
                item = futures[future]
                _watchlist_status[item["uid"]] = {
                    "status": "offline",
                    "error": str(exc),
                    "updated_at": int(time.time()),
                }

with _watchlist_lock:
    _watchlist[:] = load_watchlist()


def _watchlist_loop() -> None:
    while True:
        try:
            refresh_watchlist_status()
        except Exception as exc:
            print(f"[Watchlist] Refresh failed: {exc}")
        time.sleep(0.1)


# ── Proto helpers ─────────────────────────────────────────────────────────────

class ProtoDecodeError(ValueError):
    pass


def read_varint(data: bytes, offset: int) -> tuple[int, int]:
    shift = result = 0
    while offset < len(data):
        byte = data[offset]; offset += 1
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, offset
        shift += 7
        if shift > 70:
            raise ProtoDecodeError("varint too long")
    raise ProtoDecodeError("truncated varint")


def try_text(value: bytes) -> str | None:
    try:
        text = value.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if text and all(c in "\t\n\r" or ord(c) >= 32 for c in text):
        return text
    return None


def parse_proto_fields(data: bytes, depth: int = 0) -> dict[str, Any]:
    if depth > 12:
        raise ProtoDecodeError("nesting too deep")
    offset = 0
    parsed: dict[str, Any] = {}
    while offset < len(data):
        tag, offset = read_varint(data, offset)
        if tag == 0:
            raise ProtoDecodeError("invalid tag")
        field_no = tag >> 3
        wire = tag & 0x07
        key = str(field_no)
        if wire == 0:
            v, offset = read_varint(data, offset)
            parsed[key] = {"wire_type": "varint", "data": v}
        elif wire == 1:
            if offset + 8 > len(data): raise ProtoDecodeError("truncated fixed64")
            parsed[key] = {"wire_type": "fixed64", "data": data[offset:offset+8].hex()}
            offset += 8
        elif wire == 2:
            sz, offset = read_varint(data, offset)
            end = offset + sz
            if end > len(data): raise ProtoDecodeError("truncated length field")
            raw = data[offset:end]; offset = end
            if raw:
                try:
                    nested = parse_proto_fields(raw, depth + 1)
                    parsed[key] = {"wire_type": "length_delimited", "data": nested or try_text(raw) or raw.hex()}
                except ProtoDecodeError:
                    parsed[key] = {"wire_type": "length_delimited", "data": try_text(raw) or raw.hex()}
            else:
                parsed[key] = {"wire_type": "length_delimited", "data": {}}
        elif wire == 5:
            if offset + 4 > len(data): raise ProtoDecodeError("truncated fixed32")
            parsed[key] = {"wire_type": "fixed32", "data": data[offset:offset+4].hex()}
            offset += 4
        else:
            raise ProtoDecodeError(f"unsupported wire type {wire}")
    return parsed


def parse_proto_raw(data: bytes) -> dict[int, Any]:
    offset = 0
    parsed: dict[int, Any] = {}
    while offset < len(data):
        tag, offset = read_varint(data, offset)
        if tag == 0: raise ProtoDecodeError("invalid tag")
        fn = tag >> 3; wire = tag & 0x07
        if wire == 0:
            parsed[fn], offset = read_varint(data, offset)
        elif wire == 1:
            if offset + 8 > len(data): raise ProtoDecodeError("truncated fixed64")
            parsed[fn] = data[offset:offset+8]; offset += 8
        elif wire == 2:
            sz, offset = read_varint(data, offset)
            end = offset + sz
            if end > len(data): raise ProtoDecodeError("truncated length field")
            parsed[fn] = data[offset:end]; offset = end
        elif wire == 5:
            if offset + 4 > len(data): raise ProtoDecodeError("truncated fixed32")
            parsed[fn] = data[offset:offset+4]; offset += 4
        else:
            raise ProtoDecodeError(f"unsupported wire type {wire}")
    return parsed


def pv(fields: dict, field: int, default: Any = None) -> Any:
    item = fields.get(str(field))
    return item.get("data", default) if item else default


def raw_text(fields: dict[int, Any], field: int, default: str = "") -> str:
    v = fields.get(field)
    if isinstance(v, bytes): return try_text(v) or default
    return default if v is None else str(v)


# ── Packet helpers ────────────────────────────────────────────────────────────

def encode_varint(value: int) -> bytes:
    if value < 0: return b""
    out = []
    while True:
        b = value & 0x7F; value >>= 7
        out.append(b | 0x80 if value else b)
        if not value: break
    return bytes(out)


def encode_vf(fn: int, v: int) -> bytes:
    return encode_varint((fn << 3) | 0) + encode_varint(v)


def encode_lf(fn: int, v: str | bytes) -> bytes:
    raw = v.encode() if isinstance(v, str) else v
    return encode_varint((fn << 3) | 2) + encode_varint(len(raw)) + raw


def create_proto(fields: dict[int, Any]) -> bytes:
    out = bytearray()
    for fn, v in fields.items():
        if isinstance(v, dict): out += encode_lf(fn, create_proto(v))
        elif isinstance(v, int): out += encode_vf(fn, v)
        elif isinstance(v, (str, bytes)): out += encode_lf(fn, v)
    return bytes(out)


def encrypt_packet(hex_payload: str, key: bytes, iv: bytes) -> str:
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(bytes.fromhex(hex_payload), 16)).hex()


def decode_hex(value: int) -> str:
    h = hex(value)[2:]
    return ("0" + h) if len(h) == 1 else h


def packet_with_header(hex_payload: str, ptype: str, key: bytes, iv: bytes) -> bytes:
    enc = encrypt_packet(hex_payload, key, iv)
    size = decode_hex(len(enc) // 2)
    pad_map = {2: "000000", 3: "00000", 4: "0000", 5: "000"}
    header = ptype + pad_map.get(len(size), "000000")
    return bytes.fromhex(header + size + enc)


def encode_uid(uid: int) -> str:
    return create_proto({1: int(uid)}).hex()[2:]


def status_request_packet(uid: str, key: bytes, iv: bytes) -> bytes:
    # Match exact format from xPARA.py SendInFoPaCKeT / GeT_Status
    encoded = encode_uid(int(uid))
    uid_len = len(encoded)
    if uid_len == 8:
        hex_payload = f"080112080a04{encoded}1005"
    else:
        hex_payload = f"080112090A05{encoded}1005"
    return packet_with_header(hex_payload, "0F15", key, iv)


def user_agent() -> str:
    return "GarenaMSDK/5.5.2P3(SM-A125F;Android 11;en-US;USA;)"


# ── Login helpers ─────────────────────────────────────────────────────────────

def get_tokens(uid: str, password: str) -> tuple[str | None, str | None]:
    resp = requests.post(
        GARENA_TOKEN_URL,
        headers={
            "Host": "100067.connect.garena.com",
            "User-Agent": user_agent(),
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "close",
        },
        data={
            "uid": uid, "password": password,
            "response_type": "token", "client_type": "2",
            "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
            "client_id": "100067",
        },
        timeout=12,
    )
    if resp.status_code != 200:
        return None, None
    d = resp.json()
    return d.get("open_id"), d.get("access_token")


def public_ip() -> str:
    try:
        return requests.get("https://api.ipify.org", timeout=5).text.strip()
    except Exception:
        return "0.0.0.0"


# Cache public IP and login URL so we don't hit external APIs on every reconnect
_cached_public_ip: str | None = None
_cached_login_url: tuple[str, str] | None = None
_login_cache_lock = threading.Lock()


def public_ip_cached() -> str:
    global _cached_public_ip
    if _cached_public_ip is not None:
        return _cached_public_ip
    with _login_cache_lock:
        if _cached_public_ip is None:
            _cached_public_ip = public_ip()
    return _cached_public_ip


def resolve_login_url() -> tuple[str, str]:
    global _cached_login_url
    if _cached_login_url is not None:
        return _cached_login_url
    with _login_cache_lock:
        if _cached_login_url is not None:
            return _cached_login_url
        result = _resolve_login_url_uncached()
        _cached_login_url = result
    return _cached_login_url


def _resolve_login_url_uncached() -> tuple[str, str]:
    gv = DEFAULT_GAME_VERSION
    try:
        from google_play_scraper import app as play_app
        gv = play_app("com.dts.freefireth", lang="fr", country="fr").get("version", gv)
    except Exception:
        pass
    try:
        url = (
            f"https://version.ggwhitehawk.com/live/ver.php?version={gv}"
            "&lang=en&device=android&channel=android&appsttore=googleplay"
            "&region=ME&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
            "&device_name=google%20G011A&device_CPU=ARMv7%20VFPv3%20NEON%20VMH"
            "&device_GPU=Adreno%20(TM)%20640&device_mem=1993"
        )
        d = requests.get(url, timeout=12).json()
        return d.get("server_url", DEFAULT_LOGIN_URL), d.get("latest_release_version", DEFAULT_RELEASE_VERSION)
    except Exception:
        return DEFAULT_LOGIN_URL, DEFAULT_RELEASE_VERSION


def major_login_payload(open_id: str, access_token: str, region: str = "IND") -> bytes:
    fields = bytearray()
    fields += encode_lf(3, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    fields += encode_lf(4, "free fire")
    fields += encode_lf(7, DEFAULT_GAME_VERSION)
    fields += encode_lf(20, public_ip_cached())
    fields += encode_lf(21, "en")
    fields += encode_lf(22, open_id)
    fields += encode_lf(26, region.upper())
    fields += encode_lf(29, access_token)
    for f in (76, 78, 79): fields += encode_vf(f, 2)
    fields += encode_vf(88, 4)
    fields += encode_vf(97, 1)
    fields += encode_vf(98, 1)
    fields += encode_lf(99, "4")
    fields += encode_lf(100, "4")
    return AES.new(STATIC_AES_KEY, AES.MODE_CBC, STATIC_AES_IV).encrypt(pad(bytes(fields), 16))


def post_major_login(payload: bytes, login_url: str, release_version: str) -> bytes | None:
    resp = requests.post(
        f"{login_url}MajorLogin", data=payload,
        headers={
            "User-Agent": user_agent(), "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip", "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.11f1", "X-GA": "v1 1",
            "ReleaseVersion": release_version,
        },
        verify=False, timeout=15,
    )
    return resp.content if resp.status_code == 200 else None


def create_auth_token(account_uid: int, token: str, timestamp: int, key: bytes, iv: bytes) -> str:
    uid_hex = hex(account_uid)[2:]
    pad_map = {8: "00000000", 10: "000000"}
    uid_pad = pad_map.get(len(uid_hex), "0000000")
    enc_token = encrypt_packet(token.encode().hex(), key, iv)
    enc_len = hex(len(enc_token) // 2)[2:]
    return f"0115{uid_pad}{uid_hex}{decode_hex(timestamp)}00000{enc_len}{enc_token}"


# ── Bot connection ────────────────────────────────────────────────────────────

def _disconnect() -> None:
    """Close socket and reset state. Must NOT be called while holding _bot_lock."""
    with _bot_lock:
        sock = _bot.get("sock")
        if sock:
            try: sock.close()
            except Exception: pass
        _bot.update({
            "sock": None, "key": None, "iv": None,
            "connected": False, "account_uid": None,
            "account_name": None, "region": None,
            "endpoint": None, "connected_at": None,
        })


def _connect() -> tuple[bool, str]:
    """
    Full login + socket connect sequence.
    Returns (success, message).
    Must be called while holding _connect_lock but NOT _bot_lock.
    """
    _disconnect()
    try:
        uid, password = load_config()
        print(f"[Bot] Logging in as UID {uid}...")

        open_id, access_token = get_tokens(uid, password)
        if not open_id or not access_token:
            raise RuntimeError("Garena token request failed — check credentials.")

        login_url, release_version = resolve_login_url()
        payload = major_login_payload(open_id, access_token)

        login_resp = post_major_login(payload, login_url, release_version)
        if not login_resp:
            raise RuntimeError("MajorLogin returned no data.")

        major = parse_proto_raw(login_resp)
        account_uid = int(major.get(1, 0) or 0)
        region      = raw_text(major, 2)
        token       = raw_text(major, 8)
        server_url  = raw_text(major, 10)
        timestamp   = int(major.get(21, 0) or 0)
        key         = major.get(22, b"")
        iv          = major.get(23, b"")

        if not all([account_uid, token, server_url, timestamp, key, iv]):
            raise RuntimeError(f"Incomplete login response fields: uid={account_uid} token={bool(token)} url={server_url}")

        ld_resp = requests.post(
            f"{server_url}/GetLoginData", data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": user_agent(), "Connection": "Keep-Alive",
                "Accept-Encoding": "gzip", "Content-Type": "application/x-www-form-urlencoded",
                "X-Unity-Version": "2018.4.11f1", "X-GA": "v1 1",
                "ReleaseVersion": release_version,
            },
            verify=False, timeout=15,
        )
        if ld_resp.status_code != 200:
            raise RuntimeError(f"GetLoginData HTTP {ld_resp.status_code}")

        ld = parse_proto_raw(ld_resp.content)
        endpoint     = raw_text(ld, 14)
        account_name = raw_text(ld, 4)

        if ":" not in endpoint:
            raise RuntimeError(f"No valid online endpoint in GetLoginData response: {endpoint!r}")

        ip, port = endpoint.split(":", 1)
        auth_token = create_auth_token(account_uid, token, timestamp, key, iv)

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        sock.settimeout(15)
        sock.connect((ip, int(port)))
        sock.sendall(bytes.fromhex(auth_token))
        sock.settimeout(10)  # shorter timeout for status requests

        with _bot_lock:
            _bot.update({
                "sock": sock, "key": key, "iv": iv,
                "connected": True,
                "account_uid": account_uid,
                "account_name": account_name,
                "region": region,
                "endpoint": endpoint,
                "connected_at": int(time.time()),
                "last_error": None,
            })

        print(f"[Bot] Connected — account: {account_name} ({account_uid}), region: {region}")
        return True, "Bot connected successfully."

    except Exception as exc:
        msg = str(exc)
        print(f"[Bot] Connection failed: {msg}")
        print(traceback.format_exc())
        with _bot_lock:
            _bot["last_error"] = msg
        return False, msg


def ensure_connected() -> tuple[bool, str]:
    """
    Return (True, ...) if bot is already connected.
    Otherwise acquire _connect_lock and call _connect().
    Safe to call from any thread.
    """
    # Fast path — read without lock (Python GIL makes bool read atomic)
    if _bot.get("connected") and _bot.get("sock"):
        return True, "already connected"

    # Serialize reconnect attempts
    with _connect_lock:
        # Re-check inside lock
        if _bot.get("connected") and _bot.get("sock"):
            return True, "already connected"
        return _connect()


# ── Background keepalive thread ───────────────────────────────────────────────

def _keepalive_loop() -> None:
    """Daemon thread: connect on startup, reconnect whenever connection drops."""
    print("[Bot] Auto-connect starting...")
    ensure_connected()
    while True:
        time.sleep(2)
        if not _bot.get("connected") or not _bot.get("sock"):
            print("[Bot] Connection lost — reconnecting...")
            ensure_connected()


# ── Status check ──────────────────────────────────────────────────────────────

def time_since(ts: int) -> tuple[int, int]:
    secs = abs(int((datetime.now() - datetime.fromtimestamp(ts)).total_seconds()))
    return (secs % 3600) // 60, secs % 60


def player_status_from_packet(fields: dict) -> dict[str, Any]:
    """
    Parse player status from decoded proto fields.
    Mirrors get_player_status() logic from xPARA.py exactly.

    Packet structure (string-keyed after parse_proto_fields):
      fields["5"]["data"]["1"]["data"] = player_data dict
      player_data["3"]["data"]  = status code (int)
      player_data["4"]["data"]  = game start timestamp
      player_data["5"]["data"]  = mode_id_5
      player_data["6"]["data"]  = mode_id_6
      player_data["8"]["data"]  = group_owner uid
      player_data["9"]["data"]  = group_count
      player_data["10"]["data"] = count_max - 1
    """
    root = pv(fields, 5, {})
    if not isinstance(root, dict):
        return {"status": "offline"}

    player = pv(root, 1, {})
    if not isinstance(player, dict):
        return {"status": "offline"}

    # status_code lives directly in player["3"]["data"] as an int
    status_code = pv(player, 3, 0) or 0
    if not isinstance(status_code, int):
        return {"status": "offline"}

    # Use player dict directly — no extra nesting level
    data = player

    group_count  = pv(data, 9, 0) or 0
    count_max    = (pv(data, 10, 0) or 0) + 1 if pv(data, 10, 0) else 0
    group_owner  = pv(data, 8, 0) or 0
    start_time   = int(pv(data, 4, 0) or 0)
    mins, secs   = time_since(start_time) if start_time else (0, 0)

    mode_id_5 = pv(data, 5)
    mode_id_6 = pv(data, 6)

    # Emulator detection — field 11: 1=emulator, 0/absent=phone
    is_emulator_raw = pv(data, 11, None)
    if is_emulator_raw is None:
        device_type = None  # unknown / not in packet
    else:
        device_type = "Emulator" if is_emulator_raw == 1 else "Phone"

    # Determine base status
    if status_code == 1:
        base = "solo"
    elif status_code == 2:
        base = "insquad"
    elif status_code in (3, 5):
        base = "ingame"
    elif status_code == 7:
        base = "matchmaking"
    elif status_code == 4:
        base = "in_room"
    elif status_code == 6:
        base = "social_island"
    else:
        base = "unknown"

    # Determine game mode
    mode_map = {
        # BR Modes
        (2, 1):  "BR Rank",
        (2, 2):  "BR Unranked",
        (1, 1):  "Bermuda",
        (1, 2):  "Bermuda Remastered",
        (1, 3):  "Purgatory",
        (1, 4):  "Kalahari",
        (1, 5):  "Solos",
        
        # Ranked Modes
        (6, 15): "CS Rank",
        (6, 1):  "Clash Squad",
        
        # Team Modes
        (1, 15): "Clash Squad",
        (1, 29): "Convoy Crunch",
        (1, 61): "Free For All",
        (1, 43): "Lone Wolf",
        
        # Training & Special
        (5, 23): "Training",
        (5, 1):  "Practice Range",
        (5, 2):  "Multiplayer",
        
        # Guild War
        (3, 1):  "Guild War",
        (3, 2):  "Guild Competition",
        
        # Other Events
        (1, 50): "Gold Rush",
        (1, 51): "Carnival",
        (1, 52): "Alchemist",
        (1, 53): "Platform Battle",
        (1, 60): "Fireman",
    }
    mode = mode_map.get((mode_id_5, mode_id_6), "Unknown")

    result: dict[str, Any] = {
        "status": base,
        "mode": mode,
        "squad_count": group_count,
        "squad_max": count_max,
        "squad_owner": group_owner,
        "playing_time": {"minutes": mins, "seconds": secs},
        "device_type": device_type,
    }

    if base == "in_room":
        result.update({
            "room_uid":     pv(data, 15, 0) or 0,
            "room_players": pv(data, 17, 0) or 0,
            "room_max":     pv(data, 18, 0) or 0,
        })

    return result


def do_status_check(uid: str) -> tuple[dict | None, str | None]:
    """Send status request over the existing socket. Caller must ensure bot is connected."""
    clean = uid.replace("***", "106").strip()
    if not clean.isdigit():
        return None, "UID must be numeric."

    # Snapshot socket/key/iv under lock, then do I/O outside lock
    with _bot_lock:
        if not _bot.get("connected") or not _bot.get("sock"):
            return None, "Bot not connected."
        sock: socket.socket = _bot["sock"]
        key: bytes = _bot["key"]
        iv: bytes  = _bot["iv"]

    try:
        with _socket_io_lock:
            sock.sendall(status_request_packet(clean, key, iv))

            # Read packets in a loop — server may send keepalive/ping packets
            # (e.g. 9900..., 0500...) before the actual status response (0f00...)
            for _ in range(10):
                raw = sock.recv(4096)
                if not raw:
                    raise OSError("Server closed connection.")

                raw_hex = raw.hex()
                print(f"[Status] Response hex prefix: {raw_hex[:20]}")

                if raw_hex.startswith("0f00"):
                    # This is the status response packet
                    payload = raw[5:]
                    parsed = parse_proto_fields(payload)
                    print(f"[Debug] Parsed fields: {json.dumps(parsed, default=str)[:20]}")
                    return player_status_from_packet(parsed), None

                # Any other packet (keepalive, ping, squad invite, etc.) — skip it
                print(f"[Status] Skipping non-status packet: {raw_hex[:8]}")

            return None, "No status response received after 10 packets."

    except socket.timeout:
        return None, "Request timed out."
    except Exception as exc:
        # Mark disconnected so keepalive thread reconnects
        with _bot_lock:
            _bot["connected"] = False
            _bot["last_error"] = str(exc)
        print(f"[Bot] Socket error during status check: {exc}")
        return None, str(exc)


# ── Flask routes ──────────────────────────────────────────────────────────────

@app.get("/")
def index():
    return render_template("viewer.html")


@app.get("/api/status/<uid>")
def api_status(uid: str):
    # Attempt 1: use existing connection
    # Attempt 2: reconnect then retry
    for attempt in range(2):
        ok, msg = ensure_connected()
        if not ok:
            return jsonify({"success": False, "error": f"Bot offline: {msg}"})

        result, error = do_status_check(uid)
        if result is not None:
            return jsonify({"success": True, "data": result})

        if attempt == 0:
            # Connection may have dropped — force reconnect and retry
            print(f"[Bot] Status check failed on attempt 1 ({error}), reconnecting...")
            with _bot_lock:
                _bot["connected"] = False
            continue

        return jsonify({"success": False, "error": error or "Unknown error"})

    return jsonify({"success": False, "error": "Failed after reconnect."})


@app.get("/api/bot_status")
def api_bot_status():
    with _bot_lock:
        return jsonify({
            "connected": bool(_bot.get("connected")),
            "account_uid": _bot.get("account_uid"),
            "account_name": _bot.get("account_name"),
            "region": _bot.get("region"),
            "endpoint": _bot.get("endpoint"),
            "connected_at": _bot.get("connected_at"),
            "last_error": _bot.get("last_error"),
        })


@app.get("/api/accounts")
def api_accounts():
    """Get all configured bot accounts."""
    try:
        accounts = load_all_accounts()
        active = get_active_account()
        return jsonify({
            "success": True,
            "accounts": accounts,
            "active_id": active.get("id")
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/accounts/add")
@login_required
def api_accounts_add():
    """Add a new bot account."""
    body = request.get_json(silent=True) or {}
    account_id = str(body.get("id", "")).strip()
    account_name = str(body.get("name", "")).strip()
    bot_uid = str(body.get("bot_uid", "")).strip()
    bot_password = str(body.get("bot_password", "")).strip()
    
    if not all([account_id, account_name, bot_uid, bot_password]):
        return jsonify({"success": False, "error": "All fields required"})
    
    try:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
        
        if "accounts" not in cfg:
            cfg["accounts"] = []
        
        # Check if account ID already exists
        if any(acc.get("id") == account_id for acc in cfg["accounts"]):
            return jsonify({"success": False, "error": "Account ID already exists"})
        
        cfg["accounts"].append({
            "id": account_id,
            "name": account_name,
            "bot_uid": bot_uid,
            "bot_password": bot_password
        })
        
        with open(config_path, "w") as f:
            json.dump(cfg, f, indent=2)
        
        return jsonify({"success": True, "message": "Account added successfully"})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/accounts/switch")
@login_required
def api_accounts_switch():
    """Switch to a different bot account."""
    body = request.get_json(silent=True) or {}
    account_id = str(body.get("id", "")).strip()
    
    if not account_id:
        return jsonify({"success": False, "error": "Account ID required"})
    
    try:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
        
        accounts = cfg.get("accounts", [])
        if not any(acc.get("id") == account_id for acc in accounts):
            return jsonify({"success": False, "error": "Account not found"})
        
        cfg["active_account"] = account_id
        
        with open(config_path, "w") as f:
            json.dump(cfg, f, indent=2)
        
        # Disconnect current bot and reconnect with new account
        _disconnect()
        
        return jsonify({"success": True, "message": f"Switched to account {account_id}"})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/accounts/remove")
@login_required
def api_accounts_remove():
    """Remove a bot account."""
    body = request.get_json(silent=True) or {}
    account_id = str(body.get("id", "")).strip()
    
    if not account_id:
        return jsonify({"success": False, "error": "Account ID required"})
    
    try:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
        
        accounts = cfg.get("accounts", [])
        if len(accounts) <= 1:
            return jsonify({"success": False, "error": "Cannot remove the last account"})
        
        cfg["accounts"] = [acc for acc in accounts if acc.get("id") != account_id]
        
        # If removed account was active, switch to first account
        if cfg.get("active_account") == account_id:
            cfg["active_account"] = cfg["accounts"][0].get("id")
            _disconnect()
        
        with open(config_path, "w") as f:
            json.dump(cfg, f, indent=2)
        
        return jsonify({"success": True, "message": "Account removed successfully"})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.get("/api/watchlist")
def api_watchlist():
    watchlist = get_watchlist()
    statuses = {item["uid"]: get_watchlist_status(item["uid"]) for item in watchlist}
    return jsonify({
        "success": True,
        "watchlist": watchlist,
        "statuses": statuses,
    })


@app.post("/api/watchlist/add")
@login_required
def api_watchlist_add():
    body = request.get_json(silent=True) or {}
    uid = str(body.get("uid", "")).strip()
    alias = str(body.get("alias", "")).strip()
    tags = str(body.get("tags", "")).strip()

    try:
        add_watchlist_uid(uid, alias, tags)
        return jsonify({"success": True, "watchlist": get_watchlist()})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/watchlist/remove")
@login_required
def api_watchlist_remove():
    body = request.get_json(silent=True) or {}
    uid = str(body.get("uid", "")).strip()
    try:
        remove_watchlist_uid(uid)
        _watchlist_status.pop(uid, None)
        return jsonify({"success": True, "watchlist": get_watchlist()})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/watchlist/refresh")
def api_watchlist_refresh():
    try:
        refresh_watchlist_status()
        return jsonify({"success": True})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/watchlist/reorder")
@login_required
def api_watchlist_reorder():
    """Reorder watchlist items based on provided UID order."""
    body = request.get_json(silent=True) or {}
    uids = body.get("uids", [])
    
    if not isinstance(uids, list):
        return jsonify({"success": False, "error": "uids must be an array"})
    
    try:
        with _watchlist_lock:
            # Create a map of uid -> item
            uid_to_item = {item["uid"]: item for item in _watchlist}
            
            # Reorder based on provided UID list
            new_list = []
            for idx, uid in enumerate(uids):
                uid = normalize_uid(uid)
                if uid in uid_to_item:
                    item = uid_to_item[uid]
                    item["order"] = idx
                    new_list.append(item)
            
            # Add any items that weren't in the reorder list (shouldn't happen)
            for item in _watchlist:
                if item["uid"] not in [uid["uid"] for uid in new_list]:
                    item["order"] = len(new_list)
                    new_list.append(item)
            
            _watchlist[:] = new_list
            save_watchlist(_watchlist)
        
        return jsonify({"success": True, "watchlist": get_watchlist()})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)})


@app.post("/api/verify_admin")
def api_verify_admin():
    """Verify admin password and grant session access."""
    body = request.get_json(silent=True) or {}
    password = str(body.get("password", "")).strip()
    
    # Load admin password from config
    try:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
        admin_password = str(cfg.get("admin_password", "")).strip()
    except Exception:
        admin_password = ""
    
    if not admin_password:
        return jsonify({"success": False, "error": "Admin password not configured."})
    
    if password == admin_password:
        session["admin_authenticated"] = True
        return jsonify({"success": True, "message": "Admin authenticated."})
    else:
        return jsonify({"success": False, "error": "Invalid admin password."})


@app.get("/admin/login")
def admin_login():
    """Admin login page."""
    if session.get("admin_authenticated"):
        return redirect(url_for("admin_panel"))
    return render_template("admin_login.html")


@app.post("/admin/login")
def admin_login_post():
    """Handle admin login submission."""
    body = request.get_json(silent=True) or {}
    password = str(body.get("password", "")).strip()
    
    try:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
        admin_password = str(cfg.get("admin_password", "")).strip()
    except Exception:
        admin_password = ""
    
    if not admin_password:
        return jsonify({"success": False, "error": "Admin password not configured."})
    
    if password == admin_password:
        session["admin_authenticated"] = True
        return jsonify({"success": True, "message": "Login successful"})
    else:
        return jsonify({"success": False, "error": "Invalid password."})


@app.get("/admin/logout")
def admin_logout():
    """Logout from admin panel."""
    session.pop("admin_authenticated", None)
    return redirect(url_for("admin_login"))


@app.get("/admin")
@app.get("/admin/")
@login_required
def admin_panel():
    return render_template("admin.html")


@app.get("/api/debug/status/<uid>")
def api_debug_status(uid: str):
    """Debug endpoint — returns full error details."""
    import traceback as tb
    log = []
    try:
        ok, msg = ensure_connected()
        log.append(f"ensure_connected: {ok} / {msg}")
        if not ok:
            return jsonify({"log": log, "error": msg})

        with _bot_lock:
            connected = _bot.get("connected")
            has_sock  = _bot.get("sock") is not None
            key       = _bot.get("key")
            iv        = _bot.get("iv")
        log.append(f"bot state: connected={connected} has_sock={has_sock} key={bool(key)} iv={bool(iv)}")

        result, error = do_status_check(uid)
        log.append(f"do_status_check: result={result} error={error}")
        return jsonify({"log": log, "result": result, "error": error})
    except Exception as exc:
        log.append(f"exception: {exc}")
        log.append(tb.format_exc())
        return jsonify({"log": log, "error": str(exc)})


@app.post("/api/reconnect")
def api_reconnect():
    _disconnect()
    ok, msg = ensure_connected()
    return jsonify({"success": ok, "message": msg})


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    print("=" * 64)
    print(APP_TITLE)
    print("=" * 64)
    print(f"Open: http://127.0.0.1:{port}")

    t = threading.Thread(target=_keepalive_loop, daemon=True, name="BotKeepalive")
    t.start()

    watchlist_thread = threading.Thread(target=_watchlist_loop, daemon=True, name="WatchlistRefresh")
    watchlist_thread.start()

    app.run(host="0.0.0.0", port=port, debug=False, threaded=True, use_reloader=False)
