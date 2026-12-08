# Decoded Project Reports

This folder contains safe disassembly reports produced from Base64 + zlib + marshal payloads.
The reports do not execute any packed payload.

## Files

- `main.dis.txt`: application entry point and startup flow
- `bot_core.dis.txt`: bot behavior and network protocol helpers
- `login_engine.dis.txt`: account login flow
- `sessions.dis.txt`: session loading and configuration
- `byte.dis.txt`, `xC4.dis.txt`, `xP.dis.txt`, `xHeaders.dis.txt`, `thunderFF_pb2.py`: packed protocol helpers
- `Pb2/*.dis.txt`: packed protobuf message definitions
- `RemoveFriend_Req_pb2.dis.txt`: remove-friend protobuf request

## Decoder

Use [decode_project.py](../decode_project.py) to regenerate the reports:

```powershell
& "$env:APPDATA\uv\python\cpython-3.14.10-windows-x86_64-none\python.exe" .\decode_project.py
```

These reports are disassemblies, not reconstructed source code. They preserve names, constants,
global references, local variables, and bytecode instructions for manual review.
