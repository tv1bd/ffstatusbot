import base64
import dis
import glob
import marshal
import re
import types
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "decoded"
PAYLOAD_PATTERN = re.compile(r"b64decode\('([^']+)'\)")


def find_payload(path: Path) -> str | None:
    match = PAYLOAD_PATTERN.search(path.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def walk_code(code: types.CodeType, parent: str = "") -> list[types.CodeType]:
    name = f"{parent}.{code.co_name}" if parent else code.co_name
    result = [(name, code)]
    for constant in code.co_consts:
        if isinstance(constant, types.CodeType):
            result.extend(walk_code(constant, name))
    return result


def decode_file(path: Path) -> None:
    payload = find_payload(path)
    if not payload:
        return

    code = marshal.loads(zlib.decompress(base64.b64decode(payload)))
    relative = path.relative_to(ROOT)
    report = OUTPUT / relative.parent / f"{relative.stem}.dis.txt"
    report.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"Decoded report for: {relative.as_posix()}",
        f"Python marshal code object: {code.co_name}",
        "",
        "Module names:",
        *[f"  {name}" for name in code.co_names],
        "",
    ]

    for qualified_name, nested in walk_code(code):
        lines.extend([
            "=" * 80,
            f"Code object: {qualified_name}",
            f"Arguments: {nested.co_varnames[:nested.co_argcount + nested.co_kwonlyargcount]}",
            f"Local variables: {', '.join(nested.co_varnames)}",
            f"Global/name references: {', '.join(nested.co_names)}",
            "",
            "Constants:",
        ])
        for constant in nested.co_consts:
            if isinstance(constant, str):
                if len(constant) <= 500:
                    lines.append(f"  {constant!r}")
            elif not isinstance(constant, types.CodeType):
                if isinstance(constant, (bytes, int, float, type(None), tuple)):
                    lines.append(f"  {constant!r}")
        lines.extend(["", "Disassembly:", ""])

        import io
        buffer = io.StringIO()
        dis.dis(nested, file=buffer, show_caches=True)
        lines.append(buffer.getvalue())
        lines.append("")

    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"Decoded {relative.as_posix()} -> {report.relative_to(ROOT).as_posix()}")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    paths = [
        *(ROOT / name for name in [
            "main.py",
            "bot_core.py",
            "login_engine.py",
            "sessions.py",
            "thunderFF_pb2.py",
            "byte.py",
            "xC4.py",
            "xHeaders.py",
            "xP.py",
            "RemoveFriend_Req_pb2.py",
        ]),
        *(ROOT / "Pb2").glob("*.py"),
    ]
    for path in sorted(set(paths)):
        if path.exists():
            decode_file(path)


if __name__ == "__main__":
    main()
