import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import status_api


_ASYNCIO = asyncio
_NAMESPACE = {
    "__name__": "bot_core",
    "__file__": str(Path(__file__).resolve()),
}

with open(str(Path(__file__).with_name("bot_core_original.py")), "r", encoding="utf-8") as _source:
    exec(compile(_source.read(), "bot_core_original.py", "exec"), _NAMESPACE)

globals().update(_NAMESPACE)


class FilteredMessage:
    def __init__(self, data):
        self._data = data

    def __getattr__(self, name):
        if name == "msg":
            return ""
        return getattr(self._data, name)


_ORIGINAL_DECODE_WHISPER = _NAMESPACE["DecodeWhisperMessage"]
_NAMESPACE["_original_decode_whisper"] = _ORIGINAL_DECODE_WHISPER


async def _decode_without_commands(hex_packet):
    response = await _ORIGINAL_DECODE_WHISPER(hex_packet)
    return SimpleNamespace(Data=FilteredMessage(response.Data))


_NAMESPACE["DecodeWhisperMessage"] = _decode_without_commands


class StatusReaderProxy:
    def __init__(self, reader, core, key, iv, role):
        self._reader = reader
        self._core = core
        self._key = key
        self._iv = iv
        self._role = role
        self._status_queue = asyncio.Queue()

    def __getattr__(self, name):
        return getattr(self._reader, name)

    async def read(self, n=-1):
        raw = await self._reader.read(n)
        if not raw:
            return raw

        if self._role == "online":
            if raw[:2] == b"\x0f\x00":
                self._status_queue.put_nowait(raw)
            return raw

        raw_hex = raw.hex()
        try:
            response = await self._core["_original_decode_whisper"](raw_hex[10:])
            data = response.Data
            message = str(getattr(data, "msg", "")).strip()
            uid = getattr(data, "uid", 0)
            chat_id = getattr(data, "Chat_ID", 0)
            chat_type = getattr(data, "chat_type", 0)

            parts = message.split()
            if parts and parts[0] == "/status":
                if len(parts) == 2 and parts[1].isdigit():
                    await self._fetch_status(parts[1], uid, chat_id, chat_type)
                else:
                    await self._send_json(
                        {"success": False, "error": "Usage: /status <uid>"},
                        uid,
                        chat_id,
                        chat_type,
                    )
        except Exception as exc:
            print(f"[status] Could not process chat packet (prefix={raw_hex[:12]}): {exc}")
        return raw

    async def _fetch_status(self, target_uid, uid, chat_id, chat_type):
        result, _ = await status_api.check_status(target_uid, self._core)
        await self._send_json(result, uid, chat_id, chat_type)

    async def _send_json(self, result, uid, chat_id, chat_type):
        message = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
        await self._core["safe_send_message"](
            chat_type,
            message,
            uid,
            chat_id,
            self._key,
            self._iv,
        )


class AsyncioProxy:
    def __init__(self, core):
        self._core = core
        self._chat_endpoints = set()
        self._online_endpoints = set()

    def __getattr__(self, name):
        return getattr(_ASYNCIO, name)

    def register_chat(self, host, port):
        self._chat_endpoints.add((str(host), int(port)))

    def register_online(self, host, port):
        self._online_endpoints.add((str(host), int(port)))

    async def open_connection(self, host=None, port=None, *args, **kwargs):
        reader, writer = await _ASYNCIO.open_connection(host, port, *args, **kwargs)
        endpoint = (str(host), int(port))
        if endpoint in self._online_endpoints:
            proxy = StatusReaderProxy(
                reader,
                self._core,
                self._core["control_key"],
                self._core["control_iv"],
                "online",
            )
            self._core["_status_reader"] = proxy
            self._core["online_writer"] = writer
            status_api.register_core(self._core)
            return proxy, writer
        if endpoint not in self._chat_endpoints:
            return reader, writer
        return StatusReaderProxy(
            reader,
            self._core,
            self._core["control_key"],
            self._core["control_iv"],
            "chat",
        ), writer


_ASYNCIO_PROXY = AsyncioProxy(_NAMESPACE)
_NAMESPACE["asyncio"] = _ASYNCIO_PROXY
globals()["asyncio"] = _ASYNCIO_PROXY

_ORIGINAL_TCP_CHAT = _NAMESPACE["TcPChaT"]
_ORIGINAL_TCP_ONLINE = _NAMESPACE["TcPOnLine"]


async def TcPChaT(ip, port, AutHToKen, key, iv, login_data, ready_event, region, reconnect_delay=0.5):
    _NAMESPACE["control_key"] = key
    _NAMESPACE["control_iv"] = iv
    _ASYNCIO_PROXY.register_chat(ip, port)
    await _ORIGINAL_TCP_CHAT(
        ip,
        port,
        AutHToKen,
        key,
        iv,
        login_data,
        ready_event,
        region,
        reconnect_delay,
    )


async def TcPOnLine(ip, port, key, iv, AutHToKen, reconnect_delay=0.5):
    _NAMESPACE["control_key"] = key
    _NAMESPACE["control_iv"] = iv
    _ASYNCIO_PROXY.register_online(ip, port)
    await _ORIGINAL_TCP_ONLINE(
        ip,
        port,
        key,
        iv,
        AutHToKen,
        reconnect_delay,
    )
