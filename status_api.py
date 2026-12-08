import asyncio
import hmac
import os
import time
from typing import Any

from aiohttp import web
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


_CORES: list[dict[str, Any]] = []


class ProtoDecodeError(ValueError):
    pass


def register_core(core: dict[str, Any]) -> None:
    if not any(item is core for item in _CORES):
        _CORES.append(core)


def _read_varint(data: bytes, offset: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while offset < len(data):
        byte = data[offset]
        offset += 1
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, offset
        shift += 7
        if shift > 70:
            raise ProtoDecodeError("varint too long")
    raise ProtoDecodeError("truncated varint")


def _parse_fields(data: bytes, depth: int = 0) -> dict[str, Any]:
    if depth > 12:
        raise ProtoDecodeError("nesting too deep")
    parsed: dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = _read_varint(data, offset)
        if tag == 0:
            raise ProtoDecodeError("invalid tag")
        field_no, wire = tag >> 3, tag & 7
        if wire == 0:
            value, offset = _read_varint(data, offset)
        elif wire == 1:
            if offset + 8 > len(data):
                raise ProtoDecodeError("truncated fixed64")
            value = data[offset:offset + 8].hex()
            offset += 8
        elif wire == 2:
            size, offset = _read_varint(data, offset)
            end = offset + size
            if end > len(data):
                raise ProtoDecodeError("truncated length field")
            value = data[offset:end]
            offset = end
        elif wire == 5:
            if offset + 4 > len(data):
                raise ProtoDecodeError("truncated fixed32")
            value = data[offset:offset + 4].hex()
            offset += 4
        else:
            raise ProtoDecodeError(f"unsupported wire type {wire}")
        parsed[str(field_no)] = {"data": value}
    return parsed


def _field(fields: dict[str, Any], number: int, default: Any = None) -> Any:
    item = fields.get(str(number))
    return item.get("data", default) if item else default


def _encode_varint(value: int) -> bytes:
    if value < 0:
        return b""
    output = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        output.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(output)


def _encode_proto(fields: dict[int, Any]) -> bytes:
    output = bytearray()
    for number, value in fields.items():
        if isinstance(value, dict):
            raw = _encode_proto(value)
            output += _encode_varint((number << 3) | 2)
            output += _encode_varint(len(raw))
            output += raw
        elif isinstance(value, int):
            output += _encode_varint(number << 3)
            output += _encode_varint(value)
    return bytes(output)


def _as_bytes(value: Any) -> bytes:
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        try:
            return bytes.fromhex(value)
        except ValueError:
            return value.encode()
    return bytes(value)


def _status_request_packet(uid: str, key: Any, iv: Any) -> bytes:
    encoded_uid = _encode_proto({1: int(uid)}).hex()[2:]
    if len(encoded_uid) == 8:
        payload = f"080112080a04{encoded_uid}1005"
    else:
        payload = f"080112090A05{encoded_uid}1005"
    encrypted = AES.new(_as_bytes(key), AES.MODE_CBC, _as_bytes(iv)).encrypt(
        pad(bytes.fromhex(payload), AES.block_size)
    ).hex()
    size = f"{len(encrypted) // 2:02x}"
    padding = {2: "000000", 3: "00000", 4: "0000", 5: "000"}.get(len(size), "000000")
    return bytes.fromhex("0F15" + padding + size + encrypted)


def _status_from_packet(raw: bytes) -> dict[str, Any]:
    fields = _parse_fields(raw[5:])
    root = _field(fields, 5, {})
    if isinstance(root, bytes):
        root = _parse_fields(root)
    player = _field(root, 1, {}) if isinstance(root, dict) else {}
    if isinstance(player, bytes):
        player = _parse_fields(player)
    if not isinstance(player, dict):
        return {"status": "offline"}

    code = _field(player, 3, 0) or 0
    start_time = int(_field(player, 4, 0) or 0)
    elapsed = max(0, int(time.time()) - start_time) if start_time else 0
    minutes, seconds = divmod(elapsed, 60)
    mode_ids = (_field(player, 5), _field(player, 6))
    status_map = {
        1: "solo",
        2: "insquad",
        3: "ingame",
        4: "in_room",
        5: "ingame",
        6: "social_island",
        7: "matchmaking",
    }
    mode_map = {
        (2, 1): "BR Rank",
        (2, 2): "BR Unranked",
        (1, 1): "Bermuda",
        (1, 2): "Bermuda Remastered",
        (1, 3): "Purgatory",
        (1, 4): "Kalahari",
        (1, 15): "Clash Squad",
        (6, 15): "CS Rank",
        (6, 1): "Clash Squad",
        (5, 23): "Training",
        (5, 1): "Practice Range",
        (5, 2): "Multiplayer",
        (3, 1): "Guild War",
        (3, 2): "Guild Competition",
    }
    device = _field(player, 11, None)
    result = {
        "status": status_map.get(code, "unknown"),
        "mode": mode_map.get(mode_ids, "Unknown"),
        "squad_count": _field(player, 9, 0) or 0,
        "squad_max": (_field(player, 10, 0) or 0) + 1 if _field(player, 10, 0) else 0,
        "squad_owner": _field(player, 8, 0) or 0,
        "playing_time": {"minutes": minutes, "seconds": seconds},
        "device_type": None if device is None else ("Emulator" if device == 1 else "Phone"),
    }
    if result["status"] == "in_room":
        result.update({
            "room_uid": _field(player, 15, 0) or 0,
            "room_players": _field(player, 17, 0) or 0,
            "room_max": _field(player, 18, 0) or 0,
        })
    return result


async def check_status(uid: str, core: dict[str, Any] | None = None) -> tuple[dict[str, Any], int]:
    clean_uid = str(uid).strip()
    if not clean_uid.isdigit():
        return {"success": False, "error": "UID must be numeric."}, 400
    if not 1 <= len(clean_uid) <= 12:
        return {"success": False, "error": "UID length is invalid."}, 400

    candidates = [core] if core is not None else list(reversed(_CORES))
    for current in candidates:
        if current is None:
            continue
        reader = current.get("_status_reader")
        writer = current.get("online_writer")
        if reader is None or writer is None or writer.is_closing():
            continue

        lock = current.get("_status_api_lock")
        if lock is None:
            lock = asyncio.Lock()
            current["_status_api_lock"] = lock

        try:
            async with lock:
                while not reader._status_queue.empty():
                    reader._status_queue.get_nowait()
                packet = _status_request_packet(
                    clean_uid,
                    current.get("control_key"),
                    current.get("control_iv"),
                )
                writer.write(packet)
                await writer.drain()
                raw = await asyncio.wait_for(reader._status_queue.get(), timeout=8)
                return {"success": True, "data": _status_from_packet(raw)}, 200
        except asyncio.TimeoutError:
            return {"success": False, "error": "No status response received before timeout."}, 504
        except Exception as exc:
            print(f"[API] Status query failed: {exc!r}")
            return {"success": False, "error": "Bot connection error."}, 502

    return {"success": False, "error": "No logged-in online bot connection is ready."}, 503


def _configured_api_key() -> str:
    return (os.getenv("STATUS_API_KEY") or "").strip()


def _is_authorized(request: web.Request) -> bool:
    key = _configured_api_key()
    if not key:
        # No key configured: only requests from this machine are allowed.
        peer = request.remote or ""
        return peer in ("127.0.0.1", "::1", "::ffff:127.0.0.1")
    return hmac.compare_digest(key, request.headers.get("X-API-Key", ""))


async def _api_status(request: web.Request) -> web.Response:
    if not _is_authorized(request):
        return web.json_response(
            {"success": False, "error": "Unauthorized. Send the X-API-Key header."}, status=401
        )
    result, status_code = await check_status(request.match_info["uid"])
    return web.json_response(result, status=status_code)


async def _api_health(_request: web.Request) -> web.Response:
    ready = any(
        core.get("_status_reader") is not None
        and core.get("online_writer") is not None
        and not core["online_writer"].is_closing()
        for core in _CORES
    )
    return web.json_response({"success": True, "bot_ready": ready})


async def start_server() -> web.AppRunner:
    app = web.Application()
    app.router.add_get("/api/status/{uid}", _api_status)
    app.router.add_get("/health", _api_health)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    platform_port = os.getenv("PORT")  # set by Render and similar hosts
    port = int(platform_port or os.getenv("STATUS_API_PORT") or "5000")
    host = os.getenv("STATUS_API_HOST") or ("0.0.0.0" if platform_port else "127.0.0.1")
    if host not in ("127.0.0.1", "localhost", "::1") and not _configured_api_key():
        raise RuntimeError(
            "Refusing to bind the Status API to a non-local address without STATUS_API_KEY "
            "set in the environment. Set a key or keep the host local."
        )
    site = web.TCPSite(runner, host, port)
    await site.start()
    print(f"[API] Status API listening at http://{host}:{port}")
    if _configured_api_key():
        print("[API] API key authentication is enabled (X-API-Key header required).")
    else:
        print("[API] No STATUS_API_KEY set: only requests from 127.0.0.1 are accepted.")
    return runner
